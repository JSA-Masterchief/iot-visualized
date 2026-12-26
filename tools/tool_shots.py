"""Capture the screenshots of each tool that the home page and /tools/ show (site/assets/tools/<name>-320/-800/-1600.webp).

    python tools/tool_shots.py              # every shot, one browser, one after another
    python tools/tool_shots.py builder pins # just those shots
    python tools/tool_shots.py --list

Each shot loads a page of the local site in headless Edge/Chrome, puts the tool into a telling state (a simulation running,
the debugger paused on a breakpoint, a logic analyser decoding SPI...) and saves a 1000x625 CSS-pixel frame at two sizes.
Regenerate after a UI change, then rebuild the site. Needs: pip install websockets pillow
Shots that need the simulator use firmware from site/sim/, so run tools/build_sim.py first if that folder is empty.
"""
import asyncio, base64, functools, http.server, io, json, os, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

import websockets
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = SITE / "assets" / "tools"
BROWSERS = [os.environ.get("BROWSER", ""), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium"]
W, H = 1000, 625          # frame size in CSS pixels; saved at 800x500 and 1600x1000 (16:10 after a small crop)
FRAME = (W, 625)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


class Session:
    """A tiny Chrome DevTools driver: one browser, one tab, killed at the end."""

    def __init__(self, w=1440, h=900):
        self.w, self.h, self.logs = w, h, []

    async def __aenter__(self):
        class Q(http.server.SimpleHTTPRequestHandler):
            extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript", ".wasm": "application/wasm", ".js": "text/javascript"}
            def log_message(self, *a): pass
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(SITE)))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        exe = next(b for b in BROWSERS if b and Path(b).exists())
        self.port, self.prof = free_port(), tempfile.mkdtemp()
        self.proc = subprocess.Popen([exe, "--headless=new", f"--remote-debugging-port={self.port}", f"--user-data-dir={self.prof}",
                                      "--enable-unsafe-swiftshader", "--hide-scrollbars", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("browser pid", self.proc.pid)
        for _ in range(80):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json")); break
            except Exception:
                time.sleep(.25)
        self.ws = await websockets.connect([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"], max_size=200_000_000)
        self.n, self.pending = 0, {}
        self.reader = asyncio.create_task(self._read())
        await self.cmd("Runtime.enable"); await self.cmd("Page.enable")
        await self.viewport(self.w, self.h)
        return self

    async def _read(self):
        async for m in self.ws:
            r = json.loads(m)
            if "id" in r and r["id"] in self.pending:
                self.pending.pop(r["id"]).set_result(r)
            elif r.get("method") == "Runtime.exceptionThrown":
                self.logs.append("EXC " + str(r["params"]["exceptionDetails"].get("exception", {}).get("description", ""))[:300])

    async def cmd(self, m, **pa):
        self.n += 1; i = self.n
        fut = asyncio.get_event_loop().create_future(); self.pending[i] = fut
        await self.ws.send(json.dumps({"id": i, "method": m, "params": pa}))
        r = await asyncio.wait_for(fut, 90)
        if "error" in r: raise RuntimeError(m + ": " + json.dumps(r["error"]))
        return r.get("result", {})

    async def viewport(self, w, h):
        self.w, self.h = w, h
        await self.cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)

    async def ev(self, js, wait=True):
        r = await self.cmd("Runtime.evaluate", expression=js, returnByValue=True, awaitPromise=wait)
        if "exceptionDetails" in r: raise RuntimeError(json.dumps(r["exceptionDetails"])[:400])
        return r["result"].get("value")

    async def goto(self, path, ready="document.body && document.body.dataset.ready==='1'", timeout=60):
        await self.cmd("Page.navigate", url=f"{self.base}/{path}")
        for _ in range(int(timeout * 4)):
            await asyncio.sleep(.25)
            try:
                if await self.ev(ready): break
            except Exception:
                pass
        else:
            print("  TIMEOUT waiting for", ready)
        await asyncio.sleep(.8)

    async def wait(self, js, timeout=30):
        for _ in range(int(timeout * 5)):
            try:
                if await self.ev(js): return True
            except Exception:
                pass
            await asyncio.sleep(.2)
        print("  TIMEOUT:", js[:80]); return False

    async def png(self, clip=None, scale=1):
        a = dict(format="png")
        if clip: a["clip"] = dict(x=clip[0], y=clip[1], width=clip[2], height=clip[3], scale=scale)
        r = await self.cmd("Page.captureScreenshot", **a)
        return Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGB")

    async def mouse(self, kind, x, y, buttons=1):
        await self.cmd("Input.dispatchMouseEvent", type=kind, x=x, y=y, button="left", buttons=buttons if kind != "mouseReleased" else 0, clickCount=1, pointerType="mouse")

    async def click(self, x, y):
        await self.mouse("mouseMoved", x, y, 0); await asyncio.sleep(.05)
        await self.mouse("mousePressed", x, y); await asyncio.sleep(.06); await self.mouse("mouseReleased", x, y); await asyncio.sleep(.25)

    async def __aexit__(self, *a):
        try: await self.ws.close()
        except Exception: pass
        self.proc.kill(); time.sleep(1); shutil.rmtree(self.prof, ignore_errors=True); self.srv.shutdown()
        print("browser closed")


def save(img, name):
    """img: the frame at 2x (1600x1000). Writes <name>-1600.webp, -800.webp and -320.webp."""
    OUT.mkdir(parents=True, exist_ok=True)
    img = img.resize((1600, 1000), Image.LANCZOS) if img.size != (1600, 1000) else img
    img.save(OUT / f"{name}-1600.webp", "WEBP", quality=80, method=6)
    img.resize((800, 500), Image.LANCZOS).save(OUT / f"{name}-800.webp", "WEBP", quality=82, method=6)
    img.resize((320, 200), Image.LANCZOS).save(OUT / f"{name}-320.webp", "WEBP", quality=80, method=6)    # menu thumbnails
    print(f"  {name}: {(OUT / f'{name}-1600.webp').stat().st_size // 1024} KB + {(OUT / f'{name}-800.webp').stat().st_size // 1024} KB")


async def frame(s, x, y, w=W, h=625):
    """Capture the viewport rectangle (x, y, w, h) at 1.6x so a 1000x625 frame becomes 1600x1000."""
    sy = await s.ev("window.scrollY"); sx = await s.ev("window.scrollX")
    return await s.png((x + sx, y + sy, w, h), 1600 / w)    # clip is in page coordinates


async def el_rect(s, sel):
    return await s.ev(f"(()=>{{const e=document.querySelector({json.dumps(sel)});if(!e)return null;const b=e.getBoundingClientRect();return [b.left,b.top,b.width,b.height]}})()")


async def scroll_to(s, sel, top=0):
    await s.ev(f"(()=>{{const e=document.querySelector({json.dumps(sel)});window.scrollTo(0,e.getBoundingClientRect().top+scrollY-({top}))}})()")
    await asyncio.sleep(.6)


async def hide_bar(s):
    await s.ev("(()=>{document.querySelectorAll('header.bar,.subnav').forEach(b=>b.style.display='none')})()")


SHOTS = {}


def shot(fn):
    SHOTS[fn.__name__] = fn
    return fn


# ----------------------------------------------------------------------------------------------------- shots

async def boot_sim(s, pid, wait=2.5):
    """Open a project's 3D wiring and press Simulate this build."""
    await s.goto(f"projects/{pid}/?view=3d", ready="!!document.querySelector('.simbar button.primary')", timeout=90)
    await s.ev("document.querySelector('.simbar button.primary').click()", wait=False)
    await s.wait("!!window.iotSim && !!window.iotCode", 60)
    await asyncio.sleep(wait)


async def sim_frame(s):
    """The 3D scene plus the first row of the simulator controls, as one frame."""
    r = await el_rect(s, ".w3d")
    await scroll_to(s, ".w3d", 70)
    r = await el_rect(s, ".w3d")
    return await frame(s, r[0], r[1], r[2], 625) if r[2] >= 1000 else await frame(s, r[0], r[1], r[2], r[2] * .625)


def J(x): return json.dumps(x)


async def bscr(s, uid, pin):
    r = await s.ev(f"(()=>{{const p=__builder.stage.pinScreen({uid},{J(pin)});return p?JSON.stringify([p.x,p.y]):null}})()")
    return json.loads(r) if r else None


async def bpart(s, uid):
    return json.loads(await s.ev(f"(()=>{{const p=__builder.stage.partScreen({uid});return JSON.stringify([p.x,p.y])}})()"))


async def drag(s, x1, y1, x2, y2, steps=12):
    await s.mouse("mouseMoved", x1, y1, 0); await s.mouse("mousePressed", x1, y1)
    for i in range(1, steps + 1):
        await s.mouse("mouseMoved", x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps); await asyncio.sleep(.03)
    await s.mouse("mouseReleased", x2, y2); await asyncio.sleep(.9)


async def plug(s, uid, pin, bb, hole):
    """Drag part uid with the mouse until its pin lands over a breadboard hole (the Builder then plugs it in)."""
    await s.ev("__builder.setTool('move')")
    await s.ev(f"__builder.select({{kind:'part',id:{uid}}})"); await asyncio.sleep(.4)
    a, h, c = await bscr(s, uid, pin), await bscr(s, bb, hole), await bpart(s, uid)
    await drag(s, c[0], c[1], c[0] + h[0] - a[0], c[1] + h[1] - a[1])


async def pin_id(s, uid, name):
    return await s.ev(f"(()=>{{const b=__builder;const pl=b.circuit.parts.find(p=>p.uid=={uid});return b.P.get(pl.id).pins.find(q=>q.id=={J(name)}||q.name=={J(name)}).id}})()")


async def wire(s, ua, pa, ub, pb):
    pa, pb = await pin_id(s, ua, pa), await pin_id(s, ub, pb)
    await s.click(*await bscr(s, ua, pa))
    b = await bscr(s, ub, pb)
    await s.mouse("mouseMoved", b[0] - 4, b[1] - 4, 0); await asyncio.sleep(.15); await s.mouse("mouseMoved", *b, 0); await asyncio.sleep(.3)
    await s.click(*b)


@shot
async def builder(s):
    """Circuit Builder: an Uno, a breadboard, an LED and a resistor plugged in, two jumper wires, the checks passing."""
    await s.viewport(1440, 900)
    await s.goto("build/?add=breadboard-half,arduino-uno-r3,led-5mm,resistor", timeout=90); await asyncio.sleep(2.5)
    await s.ev("localStorage.clear()")
    await s.ev("__builder.stage.fit('top')"); await asyncio.sleep(.5)
    await plug(s, 3, "A", 1, "d10"); await plug(s, 4, "L1", 1, "b10")
    await s.ev("__builder.select(null)")
    await s.ev("document.querySelector('#t-wire').click()"); await s.ev("__builder.stage.fit('top')"); await asyncio.sleep(.6)
    await wire(s, 2, "D8", 1, "a14"); await wire(s, 1, "a9", 2, "GND")
    await s.ev("document.querySelector('#t-move').click()"); await s.ev("__builder.select(null); __builder.stage.fit()"); await asyncio.sleep(.8)
    await s.ev("document.querySelector('[data-tab=run]').click()"); await asyncio.sleep(1)
    blink = "void setup() {\n  Serial.begin(115200);\n  pinMode(8, OUTPUT);\n}\n\nvoid loop() {\n  digitalWrite(8, HIGH);   // LED on\n  Serial.println(\"LED on\");\n  delay(400);\n  digitalWrite(8, LOW);    // LED off\n  Serial.println(\"LED off\");\n  delay(400);\n}\n"
    await s.wait("!!document.querySelector('.ced textarea')", 20)
    await s.ev(f"(()=>{{const t=document.querySelector('.ced textarea');t.value={J(blink)};t.dispatchEvent(new Event('input',{{bubbles:true}}))}})()")
    await asyncio.sleep(.4)
    await s.ev("[...document.querySelectorAll('button')].find(b=>b.textContent==='Compile & run').click()", wait=False)
    await s.wait("!!window.iotRun", 120); await asyncio.sleep(.3)
    # wait for the LED to be lit
    for _ in range(60):
        if await s.ev("[...window.iotRun.sim.parts.values()].some(p=>p.id==='led-5mm'&&p.state.b>0.2)"): break
        await asyncio.sleep(.1)
    await s.ev("['#bd-card','#bd-toast','#bd-tip'].forEach(q=>{const e=document.querySelector(q);if(e)e.style.display='none'})")
    await asyncio.sleep(.5)
    return await frame(s, 326, 58, 1114, 696)


@shot
async def simulate(s):
    """A project running in the 3D scene: the OLED shows the readings, the sliders stand in for the sensor."""
    await s.viewport(1440, 900)
    await boot_sim(s, "bme280-oled-weather", 3)
    await s.ev("(()=>{const h=iotSim.host;h.camera.position.lerp(h.controls.target,.28);h.controls.update()})()"); await asyncio.sleep(.8)
    await hide_bar(s); await s.ev("document.querySelectorAll('.wview .note').forEach(e=>e.style.display='none')")
    await scroll_to(s, ".w3d", 0)
    r = await el_rect(s, ".w3d")
    return await frame(s, r[0] - 30, r[1] + 20, r[2] + 60, (r[2] + 60) * .625)


async def open_code(s):
    await s.ev("document.querySelector('.codepanel summary').click()"); await asyncio.sleep(.8)


@shot
async def code(s):
    """Edit-and-run: the sketch changed in the editor, compiled in the browser, running in the scene."""
    await s.viewport(1440, 900)
    await boot_sim(s, "knight-rider-595", 2)
    await open_code(s)
    await s.ev("(()=>{const t=document.querySelector('.ced textarea');t.value=t.value.replace(/delay\(80\)/g,'delay(35)').replace('// QA to QH','// QA to QH, faster than the original');t.dispatchEvent(new Event('input',{bubbles:true}))})()")
    await s.ev("[...document.querySelectorAll('.codepanel button')].find(b=>b.textContent==='Compile & run').click()", wait=False)
    await s.wait("/Running your code/.test(document.querySelector('.cstat')?.textContent||'')", 90)
    await asyncio.sleep(1)
    await hide_bar(s); await scroll_to(s, ".codepanel", 20)
    r = await el_rect(s, ".codepanel")
    return await frame(s, r[0] - 20, r[1] - 4, r[2] + 40, (r[2] + 40) * .625)


async def gutclick(s, line):
    r = await s.ev(f"""(()=>{{document.querySelector('.ced').scrollIntoView({{block:'start'}});const pane=document.querySelector('.ced .pane'),lh=19.375;pane.scrollTop=Math.max(0,({line}-6)*lh);pane.dispatchEvent(new Event('scroll'));
      const d=document.querySelectorAll('.ced .gut div')[{line}-1].getBoundingClientRect();return [d.left+d.width/2,d.top+d.height/2]}})()""")
    await asyncio.sleep(.2); await s.click(r[0], r[1])


@shot
async def debugger(s):
    """Step debugger: paused on a breakpoint in the sketch, with variables and the call stack."""
    await s.viewport(1440, 900)
    await boot_sim(s, "knight-rider-595", 1.5)
    await open_code(s)
    await s.wait("![...document.querySelectorAll('.codepanel .row button')].find(b=>b.textContent==='Debug')===false", 30)
    await s.ev("[...document.querySelectorAll('.codepanel .row button')].find(b=>b.textContent==='Debug').click()"); await asyncio.sleep(1)
    await gutclick(s, 25)
    await s.wait("/Breakpoint hit/.test(document.querySelector('.dbgbar .dstat')?.textContent||'')", 20)
    await asyncio.sleep(.6)
    await hide_bar(s); await scroll_to(s, ".codepanel", 20)
    r = await el_rect(s, ".codepanel")
    return await frame(s, r[0] - 100, r[1] - 4, r[2] + 200, (r[2] + 200) * .625)


@shot
async def instruments(s):
    """Logic analyzer decoding the SPI bytes a shift register receives."""
    await s.viewport(1440, 900)
    await boot_sim(s, "knight-rider-595", 3)
    await s.wait("!!window.iotInstruments", 30)
    await s.ev("document.querySelector('.instr summary').click()"); await asyncio.sleep(.8)
    await s.ev("(()=>{const a=iotInstruments;a.autoPick();a.autoDecoder();a.refreshUi&&a.refreshUi()})()")
    await asyncio.sleep(1)
    await hide_bar(s); await scroll_to(s, ".instr", 10)
    r = await el_rect(s, ".instr")
    return await frame(s, r[0] - 20, r[1] - 4, r[2] + 40, (r[2] + 40) * .625)


async def view(s, path, anchor, offset=0, w=1160, ready="document.readyState==='complete'", pause=1.4, after=None):
    """A content page at w x w*.625: load it, scroll `anchor` (a JS expression for an element) to the top, hide the sticky bars."""
    h = round(w * .625)
    await s.viewport(w, h)
    await s.goto(path, ready=ready); await asyncio.sleep(pause)
    if after: await after(s)
    await s.ev("document.querySelectorAll('header.bar,.subnav').forEach(e=>e.style.display='none')")
    await s.ev(f"(()=>{{const e={anchor};window.scrollTo(0,e.getBoundingClientRect().top+scrollY-({offset}))}})()")
    await asyncio.sleep(.6)
    return await frame(s, 0, 0, w, h)


@shot
async def pins(s):
    """Pin guide with a filter applied: only the ESP32 pins that read analog and still work with Wi-Fi."""
    async def pick(s):
        await s.ev("[...document.querySelectorAll('button')].find(b=>/Analog in that works with Wi-Fi/.test(b.textContent)).click()"); await asyncio.sleep(.6)
    return await view(s, "pins/esp32-devkitc/", "document.querySelector('.pf-bar')", 150, after=pick)


@shot
async def compare(s):
    """Board comparison table."""
    return await view(s, "compare/esp32-vs-raspberry-pi-pico/", "document.querySelector('h1')", 24)


@shot
async def wiring(s):
    """A wiring guide: the part-to-pin table with every wire checked."""
    return await view(s, "wire/adafruit-oled-128x32-i2c-with-esp32-devkitc/", "document.querySelector('h1')", 40)


@shot
async def plan(s):
    """The planner: a board plus parts, pins assigned and checked, and the starter sketch."""
    return await view(s, "plan/?board=esp32-devkitc&parts=bme280,servo-sg90,hc-sr04", "document.querySelector('h1')", 36, pause=2.5)


@shot
async def compat(s):
    """Will it work?: a 5 V sensor on a 3.3 V board, with what has to change."""
    return await view(s, "compat/?board=esp32-devkitc&part=hc-sr04", "document.querySelector('h1')", 40, pause=2)


@shot
async def projects(s):
    """The project catalogue with its board filters."""
    return await view(s, "projects/", "document.querySelector('h1')", 40)


@shot
async def embed(s):
    """An embedded 3D project, the way it looks inside someone else's page."""
    await s.viewport(1000, 625)
    await s.goto("embed/?project=bme280-oled-weather", ready="document.body.dataset.ready==='1'", timeout=90); await asyncio.sleep(2)
    await s.ev("(()=>{const b=[...document.querySelectorAll('button')].find(b=>/Run simulation/.test(b.textContent));if(b)b.click()})()"); await asyncio.sleep(5)
    return await frame(s, 0, 0, 1000, 625)


@shot
async def blocks(s):
    """Blocks editor: the project's circuit as draggable blocks, with the generated C++ beside them."""
    await s.viewport(1440, 900)
    await boot_sim(s, "ldr-night-light", 1.5)
    await open_code(s)
    await s.ev("[...document.querySelectorAll('.blkwrap button')].find(b=>b.textContent.trim()==='Blocks').click()"); await asyncio.sleep(1.5)
    await s.ev("(()=>{const b=[...document.querySelectorAll('.blkwrap button')].find(b=>/Blocks version of this project/.test(b.textContent));if(b)b.click()})()"); await asyncio.sleep(2)
    await hide_bar(s); await scroll_to(s, ".blkwrap", 10)
    r = await el_rect(s, ".blkwrap")
    return await frame(s, r[0] - 10, r[1] - 4, r[2] + 20, (r[2] + 20) * .625)


@shot
async def viewer(s):
    """The part page: a 3D model with every pin labelled; one pin selected."""
    await s.viewport(1440, 1100)
    await s.goto("components/bme280/", ready="!document.getElementById('loading')", timeout=90); await asyncio.sleep(2.5)
    await hide_bar(s)
    r = await el_rect(s, ".stage-wrap")
    w = r[3] * 1.6
    return await frame(s, r[0] + (r[2] - w) / 2, r[1], w, r[3])


@shot
async def offline(s):
    """The offline dialog: what can be saved so the Builder, simulator and compiler work without a connection."""
    await s.viewport(1000, 625)
    await s.goto("projects/knight-rider-595/", ready="document.readyState==='complete'"); await asyncio.sleep(3)
    await s.ev("(()=>{const b=[...document.querySelectorAll('button')].find(b=>/Download for offline use/.test(b.textContent));b&&b.click()})()")
    await s.wait("!!document.querySelector('dialog.offdlg[open]')", 15); await asyncio.sleep(1.5)
    return await frame(s, 0, 0, 1000, 625)


EXTRA = {}


async def main():
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    if "--list" in sys.argv:
        print("\n".join(SHOTS)); return
    todo = names or list(SHOTS)
    async with Session() as s:
        for n in todo:
            print(n)
            try:
                img = await SHOTS[n](s)
                save(img, n)
            except Exception as e:
                print("  FAILED", n, repr(e)[:300])
            for l in s.logs[-5:]: print("  log:", l)
            s.logs.clear()


if __name__ == "__main__":
    asyncio.run(main())
