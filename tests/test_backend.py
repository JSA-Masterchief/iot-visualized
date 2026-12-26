"""backend/compile_server.py: input checks, HTTP behaviour, timeouts, and (when arduino-cli is installed) real compiles.
Real compiles use the Arduino IDE's arduino-cli with its existing cores (read only) and one compile at a time."""
import json, os, sys, tempfile, threading, textwrap, unittest, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import compile_server as cs  # noqa: E402

IDE_CLI = r"C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe"
OK = "void setup(){pinMode(13,OUTPUT);} void loop(){digitalWrite(13,HIGH);delay(100);digitalWrite(13,LOW);delay(100);}"


class CheckSource(unittest.TestCase):
    def bad(self, code):
        with self.assertRaises(cs.Reject): cs.check_source(code)

    def test_ok_includes(self):
        self.assertEqual(cs.check_source('#include <Wire.h>\n#include <avr/pgmspace.h>\n#include "Servo.h"\n' + OK), {"Wire.h", "avr/pgmspace.h", "Servo.h"})

    def test_path_tricks(self):
        for c in ['#include "/etc/passwd"', "#include <../../x.h>", '#include "..\\x.h"', "#include <C:/Windows/x.h>", "#include </abs/x.h>", '#include "~/x.h"']:
            self.bad(c + "\n" + OK)

    def test_incbin_and_macros(self):
        for c in ['asm(".incbin \\"secret\\"");', 'asm(".include \\"x\\"");', "#define H <Wire.h>\n#include H", "#if __has_include(<x.h>)\n#endif", "#include <Wire.h> \\\n<x>"]:
            self.bad(c + "\n" + OK)

    def test_unknown_library(self):
        self.bad("#include <TotallyUnknownLib.h>\n" + OK)

    def test_nul(self):
        self.bad("void setup(){}\x00")

    def test_error_parser(self):
        log = "/tmp/iotc-abc/sketch/sketch.ino:12:5: error: 'x' was not declared in this scope\nC:\\x\\sketch.ino:3:1: warning: unused\nnoise"
        e = cs.parse_errors(log)
        self.assertEqual([(x["line"], x["col"], x["severity"]) for x in e], [(12, 5, "error"), (3, 1, "warning")])
        self.assertEqual(e[0]["file"], "sketch.ino")


def serve():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), cs.Handler); srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def post(srv, body, origin="https://jsa-masterchief.github.io", raw=None, ctype="application/json", path="/compile"):
    data = raw if raw is not None else json.dumps(body).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{srv.server_address[1]}{path}", data=data, method="POST", headers={"Content-Type": ctype, **({"Origin": origin} if origin else {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return r.status, json.loads(r.read()), r.headers
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read()), e.headers


class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.srv = serve(); cs._hits.clear()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def setUp(self): cs._hits.clear()

    def test_bad_inputs(self):
        s = self.srv
        self.assertEqual(post(s, {"fqbn": "evil; rm -rf /", "code": OK})[0], 400)
        self.assertEqual(post(s, {"fqbn": "arduino:avr:uno", "code": ""})[0], 400)
        self.assertEqual(post(s, {"fqbn": "arduino:avr:uno", "code": "x" * (cs.MAX_CODE + 1)})[0], 413)
        self.assertEqual(post(s, None, raw=b"not json")[0], 400)
        self.assertEqual(post(s, None, raw=b"[1,2]")[0], 400)
        self.assertEqual(post(s, {"fqbn": "arduino:avr:uno", "code": OK}, ctype="text/plain")[0], 415)
        self.assertEqual(post(s, None, raw=b"{" + b" " * (cs.MAX_BODY + 10) + b"}")[0], 413)
        self.assertEqual(post(s, {"fqbn": "arduino:avr:uno", "code": OK}, path="/nope")[0], 404)
        self.assertEqual(post(s, {"fqbn": "arduino:avr:uno", "code": '#include "/etc/passwd"'})[0], 400)
        self.assertEqual(post(s, {"fqbn": ["a"], "code": OK})[0], 400)

    def test_cors(self):
        st, _, h = post(self.srv, {"fqbn": "x", "code": OK}, origin="https://evil.example")
        self.assertEqual(st, 403); self.assertIsNone(h.get("Access-Control-Allow-Origin"))
        st, _, h = post(self.srv, {"fqbn": "x", "code": OK})
        self.assertEqual(h.get("Access-Control-Allow-Origin"), "https://jsa-masterchief.github.io")

    def test_rate_limit(self):
        old = cs.RATE_PER_MIN; cs.RATE_PER_MIN = 3
        try:
            codes = [post(self.srv, {"fqbn": "x", "code": OK})[0] for _ in range(5)]
        finally: cs.RATE_PER_MIN = old
        self.assertEqual(codes, [400, 400, 400, 429, 429])


class Timeout(unittest.TestCase):
    def test_timeout_kills(self):
        fake = Path(tempfile.mkdtemp()) / "slow.py"
        fake.write_text("import time\ntime.sleep(60)\n")
        old = (cs.CLI, cs.TIMEOUT_S); cs.CLI = [sys.executable, str(fake)]; cs.TIMEOUT_S = 1.5
        cs._cache.clear()
        try:
            r = cs.compile_sketch("arduino:avr:uno", OK + "// timeout test")
        finally: cs.CLI, cs.TIMEOUT_S = old
        self.assertFalse(r["ok"]); self.assertTrue(r.get("timeout")); self.assertLess(r["ms"], 10000)

    def test_tmp_cleaned(self):
        before = {p for p in Path(tempfile.gettempdir()).glob("iotc-*")}
        fake = Path(tempfile.mkdtemp()) / "fail.py"; fake.write_text("print('boom'); raise SystemExit(1)\n")
        old = cs.CLI; cs.CLI = [sys.executable, str(fake)]; cs._cache.clear()
        try: r = cs.compile_sketch("arduino:avr:uno", OK + "// cleanup")
        finally: cs.CLI = old
        self.assertFalse(r["ok"]); self.assertEqual({p for p in Path(tempfile.gettempdir()).glob("iotc-*")}, before)


@unittest.skipUnless(os.path.exists(IDE_CLI) and os.environ.get("REAL_COMPILE") == "1",
                     "real compiles are slow and load-dependent: set REAL_COMPILE=1 (needs the Arduino IDE's arduino-cli)")
class RealCompile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = cs.CLI; cs.CLI = IDE_CLI
        cls.user = os.environ.get("ARDUINO_DIRECTORIES_USER")
    @classmethod
    def tearDownClass(cls): cs.CLI = cls.old

    def test_avr_ok_and_cache(self):
        r = cs.compile_sketch("arduino:avr:uno", OK)
        self.assertTrue(r["ok"], r["log"]); self.assertTrue(r["hex"].startswith(":")); self.assertFalse(r.get("cached"))
        self.assertTrue(cs.compile_sketch("arduino:avr:uno", OK)["cached"])

    def test_avr_error_line(self):
        r = cs.compile_sketch("arduino:avr:uno", "void setup(){}\nvoid loop(){\n  undefinedThing();\n}\n")
        self.assertFalse(r["ok"]); e = [x for x in r["errors"] if x["severity"] == "error"][0]
        self.assertEqual(e["line"], 3); self.assertIn("undefinedThing", e["message"]); self.assertNotIn("iotc-", r["log"])

    def test_rp2040(self):
        r = cs.compile_sketch("rp2040:rp2040:rpipico", "void setup(){pinMode(LED_BUILTIN,OUTPUT);} void loop(){digitalWrite(LED_BUILTIN,!digitalRead(LED_BUILTIN));delay(200);}")
        self.assertTrue(r["ok"], r["log"]); self.assertGreater(len(r["bin_base64"]), 1000)


if __name__ == "__main__":
    unittest.main()
