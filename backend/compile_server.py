#!/usr/bin/env python3
"""Optional compile server for IoT Visualized: POST /compile {fqbn, code} -> Intel HEX (AVR) or .bin (RP2040) + compiler errors.

AVR boards (Uno, Nano, Mega) do NOT need this: the site compiles them in the browser with a WebAssembly avr-gcc. This server exists
for boards the browser cannot build yet (Raspberry Pi Pico) and for anyone who wants to run the same arduino-cli the CI uses.
Run it on your own machine (python backend/compile_server.py) or in the Docker image next to this file; the site's
COMPILE_SERVER constant (site/assets/compile-config.js) points at it.

Python 3.9+, standard library only. Security model (details in backend/README.md):
  * no shell: arduino-cli is started with an argument list; the sketch is only ever a file in a private temp dir
  * the board is chosen from a fixed list; libraries come from one pre-installed, pinned folder (no installs, no network access needed)
  * #include lines are checked (no absolute paths, no "..", no drive letters); .incbin/.include and __has_include are refused
  * compile timeout, request/code/output size caps, one compile at a time, per-IP rate limit, CORS allow-list, sha256 result cache
"""
import base64, collections, hashlib, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CLI = os.environ.get("ARDUINO_CLI", "arduino-cli")
PORT = int(os.environ.get("PORT", "8787"))
HOST = os.environ.get("HOST", "127.0.0.1")
TIMEOUT_S = float(os.environ.get("COMPILE_TIMEOUT", "30"))
BUILD_CACHE = os.environ.get("BUILD_CACHE", os.path.join(tempfile.gettempdir(), "iotc-core-cache"))   # compiled cores are reused between requests
JOBS = os.environ.get("COMPILE_JOBS", "2")
MAX_CODE = 64 * 1024                    # characters of sketch
MAX_BODY = 96 * 1024                    # bytes of request
MAX_OUT = 1024 * 1024                   # bytes of firmware returned (bin/hex)
MAX_LOG = 16 * 1024
RATE_PER_MIN = int(os.environ.get("RATE_PER_MIN", "10"))
CACHE_MAX = 256
ALLOWED_ORIGINS = {o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "https://jsa-masterchief.github.io").split(",") if o.strip()}

# fqbn -> (fqbn passed to arduino-cli, output extension, build property overrides)
BOARDS = {
    "arduino:avr:uno": ("arduino:avr:uno", ".hex"),
    "arduino:avr:nano": ("arduino:avr:nano:cpu=atmega328", ".hex"),
    "arduino:avr:mega": ("arduino:avr:mega:cpu=atmega2560", ".hex"),
    "rp2040:rp2040:rpipico": ("rp2040:rp2040:rpipico", ".bin"),
}
# Libraries a sketch may use: header -> library folder name (they must already be installed in the library dir; nothing is ever installed here)
HEADERS = {h: lib for lib, hs in {
    "Wire": ["Wire.h"], "SPI": ["SPI.h"], "EEPROM": ["EEPROM.h"], "SoftwareSerial": ["SoftwareSerial.h"], "Servo": ["Servo.h"],
    "Stepper": ["Stepper.h"], "LiquidCrystal": ["LiquidCrystal.h"],
    "Adafruit_GFX_Library": ["Adafruit_GFX.h"], "Adafruit_SSD1306": ["Adafruit_SSD1306.h"], "Adafruit_BusIO": ["Adafruit_I2CDevice.h", "Adafruit_SPIDevice.h"],
    "Adafruit_NeoPixel": ["Adafruit_NeoPixel.h"], "DHT_sensor_library": ["DHT.h"], "OneWire": ["OneWire.h"], "DallasTemperature": ["DallasTemperature.h"],
    "Adafruit_BME280_Library": ["Adafruit_BME280.h"], "Adafruit_Unified_Sensor": ["Adafruit_Sensor.h"], "Adafruit_MPU6050": ["Adafruit_MPU6050.h"],
    "Keypad": ["Keypad.h"], "NewPing": ["NewPing.h"], "IRremote": ["IRremote.hpp", "IRremote.h"], "LiquidCrystal_I2C": ["LiquidCrystal_I2C.h"],
}.items() for h in hs}

CORE_OK = re.compile(r"^(?:Arduino\.h|pins_arduino\.h|(?:avr|util)/[\w]+\.h|(?:string|math|stdio|stdlib|stdint|stdbool|ctype|limits|float|stddef|stdarg|inttypes|time|errno|assert)\.h|(?:cstdint|cstring|cmath|cstdlib|cstdio|cstddef|new|type_traits|limits|utility|algorithm)|pico/[\w/]+\.h|hardware/[\w/]+\.h)$")
INC = re.compile(r'^[ \t]*#[ \t]*(include|include_next|import)[ \t]*(?:<([^>\n]*)>|"([^"\n]*)")[ \t]*(?://[^\n]*|/\*[^\n]*)?$', re.M)
ANY_HASH_INC = re.compile(r'^[ \t]*#[ \t]*(?:include|include_next|import)\b', re.M)
BAD_TOKENS = re.compile(r'\.incbin|\.include|__has_include|\binclude_next\b|/proc/|/etc/|/dev/', re.I)
ERR = re.compile(r'^(?:.*[\\/])?([\w.\- ]+\.(?:ino|cpp|c|h|hpp)):(\d+):(?:(\d+):)?\s*(fatal error|error|warning):\s*(.+)$')


class Reject(Exception):
    def __init__(self, status, message):
        super().__init__(message); self.status = status; self.message = message


def check_source(code):
    """Raises Reject for source the server will not compile. Returns the set of headers named by #include."""
    if "\x00" in code: raise Reject(400, "NUL byte in code")
    code = re.sub(r"\\[ \t]*\r?\n", "", code)       # line splicing happens before the preprocessor reads directives
    if BAD_TOKENS.search(code): raise Reject(400, "The sketch uses a feature that is not allowed here (.incbin/.include/__has_include or a system path).")
    seen = set()
    n_all = len(ANY_HASH_INC.findall(code))
    found = INC.findall(code)
    if n_all != len(found): raise Reject(400, "An #include line is not in the plain <name.h> or \"name.h\" form (macros and line continuations are refused).")
    for _, ang, quo in found:
        name = (ang or quo).strip()
        if (not name or name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name) or ".." in name.replace("\\", "/").split("/")
                or "\\" in name or "~" in name or len(name) > 80 or not re.match(r"^[\w+.\-/]+$", name)):
            raise Reject(400, f"#include {name!r}: absolute paths and '..' are not allowed.")
        if name not in HEADERS and not CORE_OK.match(name):
            raise Reject(400, f"#include {name!r}: this library is not installed on the compile server. Available: {', '.join(sorted(HEADERS))}")
        seen.add(name)
    return seen


def parse_errors(log):
    out = []
    for line in log.splitlines():
        m = ERR.match(line)
        if m: out.append({"file": m.group(1), "line": int(m.group(2)), "col": int(m.group(3) or 0), "severity": "warning" if m.group(4) == "warning" else "error", "message": m.group(5).strip()})
    return out


def _kill_tree(p):
    try:
        if os.name == "nt": subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else: os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        try: p.kill()
        except Exception: pass


_lock = threading.Lock()                # one compile at a time: arduino-cli already uses -j cores
_cache = collections.OrderedDict()
_hits = collections.defaultdict(list)


def compile_sketch(fqbn, code):
    """Returns the JSON-able result dict. Never raises for a failed build (that is ok:false); Reject for bad input."""
    if not isinstance(fqbn, str) or fqbn not in BOARDS: raise Reject(400, f"Board {fqbn!r} is not supported. Supported: {', '.join(sorted(BOARDS))}")
    if not isinstance(code, str) or not code.strip(): raise Reject(400, "The sketch is empty.")
    if len(code) > MAX_CODE: raise Reject(413, f"The sketch is {len(code)} characters; the limit is {MAX_CODE}.")
    headers = check_source(code)
    key = hashlib.sha256(json.dumps([fqbn, code, sorted(HEADERS)]).encode()).hexdigest()
    with _lock:
        if key in _cache:
            _cache.move_to_end(key); return dict(_cache[key], cached=True)
        t0 = time.time()
        work = tempfile.mkdtemp(prefix="iotc-")
        try:
            sk = os.path.join(work, "sketch"); out = os.path.join(work, "out"); os.makedirs(sk); os.makedirs(out)
            with open(os.path.join(sk, "sketch.ino"), "w", encoding="utf-8", newline="\n") as f: f.write(code)
            real, ext = BOARDS[fqbn]; limit = TIMEOUT_S * (3 if fqbn.startswith("rp2040") else 1)   # the 32-bit core builds slower
            cmd = [*(CLI if isinstance(CLI, list) else [CLI]), "compile", "--fqbn", real, "--jobs", JOBS, "--output-dir", out, "--build-path", os.path.join(work, "build"), "--build-cache-path", BUILD_CACHE, "--no-color", sk]
            env = dict(os.environ, ARDUINO_DIRECTORIES_USER=os.environ.get("ARDUINO_DIRECTORIES_USER", "") or os.path.join(os.path.expanduser("~"), "Arduino"))
            kw = {"start_new_session": True} if os.name != "nt" else {"creationflags": 0x00000200}
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, cwd=work, **kw)
            try:
                raw, _ = p.communicate(timeout=limit)
            except subprocess.TimeoutExpired:
                _kill_tree(p); p.communicate()
                return {"ok": False, "timeout": True, "errors": [{"line": 0, "col": 0, "severity": "error", "message": f"Compile timed out after {limit:.0f} s."}], "log": "", "ms": int((time.time() - t0) * 1000)}
            log = raw.decode("utf-8", "replace").replace(work, "<tmp>")[-MAX_LOG:]
            errors = parse_errors(log)
            res = {"ok": False, "errors": errors, "log": log, "ms": int((time.time() - t0) * 1000)}
            if p.returncode == 0:
                f = next((os.path.join(out, n) for n in os.listdir(out) if n.endswith(ext) and "with_bootloader" not in n and "merged" not in n), None)
                if not f: res["errors"] = errors or [{"line": 0, "col": 0, "severity": "error", "message": "The build produced no firmware file."}]
                elif os.path.getsize(f) > MAX_OUT: res["errors"] = [{"line": 0, "col": 0, "severity": "error", "message": "Firmware is larger than the response limit."}]
                else:
                    data = open(f, "rb").read(); res["ok"] = True
                    if ext == ".hex": res["hex"] = data.decode("ascii", "replace")
                    else: res["bin_base64"] = base64.b64encode(data).decode()
            elif not errors:
                res["errors"] = [{"line": 0, "col": 0, "severity": "error", "message": (log.strip().splitlines() or ["compile failed"])[-1]}]
            _cache[key] = res
            while len(_cache) > CACHE_MAX: _cache.popitem(last=False)
            return res
        finally:
            shutil.rmtree(work, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "iotc/1"
    sys_version = ""

    def log_message(self, fmt, *a):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % a))

    def _cors(self):
        o = self.headers.get("Origin")
        if o and (o in ALLOWED_ORIGINS or "*" in ALLOWED_ORIGINS):
            self.send_header("Access-Control-Allow-Origin", o if "*" not in ALLOWED_ORIGINS else "*")
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "content-type")
            self.send_header("Access-Control-Max-Age", "600")

    def _send(self, status, obj):
        body = json.dumps(obj).encode()
        self.send_response(status); self._cors()
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff"); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.send_header("Content-Length", "0"); self.end_headers()

    def do_GET(self):
        if self.path == "/health": return self._send(200, {"ok": True, "boards": sorted(BOARDS)})
        self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        try:
            if self.path != "/compile": raise Reject(404, "not found")
            o = self.headers.get("Origin")
            if o and o not in ALLOWED_ORIGINS and "*" not in ALLOWED_ORIGINS: raise Reject(403, "origin not allowed")
            ip = self.client_address[0]; now = time.time()
            hits = _hits[ip] = [t for t in _hits[ip] if now - t < 60]
            if len(hits) >= RATE_PER_MIN: raise Reject(429, "rate limit: try again in a minute")
            hits.append(now)
            if "json" not in (self.headers.get("Content-Type") or ""): raise Reject(415, "send application/json")
            n = int(self.headers.get("Content-Length") or -1)
            if n < 0: raise Reject(411, "Content-Length required")
            if n > MAX_BODY: raise Reject(413, "request too large")
            try: req = json.loads(self.rfile.read(n))
            except Exception: raise Reject(400, "invalid JSON")
            if not isinstance(req, dict): raise Reject(400, "invalid JSON")
            self._send(200, compile_sketch(req.get("fqbn"), req.get("code")))
        except Reject as r:
            self._send(r.status, {"ok": False, "error": r.message, "errors": [{"line": 0, "col": 0, "severity": "error", "message": r.message}]})
        except Exception as e:                       # never leak paths or tracebacks
            sys.stderr.write("internal error: %r\n" % (e,))
            self._send(500, {"ok": False, "error": "internal error"})


def main():
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    srv.daemon_threads = True
    print(f"compile server on http://{HOST}:{PORT}  cli={CLI}  origins={sorted(ALLOWED_ORIGINS)}", flush=True)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass


if __name__ == "__main__":
    main()
