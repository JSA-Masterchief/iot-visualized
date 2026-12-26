"""Record the launch demo from the real site: a part page, the Circuit Builder, a compile-and-run, a project simulation and an end card.

    python tools/demo_video.py                 # record every scene, then assemble demo.mp4, demo.gif, demo-loop.gif/.mp4/.webm
    python tools/demo_video.py --assemble      # re-assemble from the cached scene recordings
    python tools/demo_video.py part build      # re-record just those scenes (then assemble)

The scenes are driven with real DevTools mouse events (smooth eased pointer, a drawn cursor and a caption bar are injected into the page),
frames come from Page.startScreencast, and ffmpeg makes the files. Scene recordings are cached in the scratch folder so a tweak to the cuts
does not need a re-record. Needs: pip install websockets pillow, and ffmpeg (set FFMPEG or have it on PATH).
"""
import asyncio, io, json, os, pickle, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_rec as D, tool_shots as ts, og_card

ROOT = Path(__file__).resolve().parent.parent
KIT = Path(r"C:\Users\Admin\Desktop\iot-launch-kit\media")
ASSETS = ROOT / "site" / "assets"
CACHE = Path(os.environ.get("DEMO_CACHE", tempfile.gettempdir())) / "iot-demo-cache"
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-125875-g5d4d3bdc61-win64-gpl\bin\ffmpeg.exe"
W, H, FPS = 1280, 720, 30
J = json.dumps


# ------------------------------------------------------------------------------------------------ helpers
async def rect(s, sel):
    return await s.ev(f"(()=>{{const e=document.querySelector({J(sel)});if(!e)return null;const b=e.getBoundingClientRect();return [b.left,b.top,b.width,b.height]}})()")


async def center(s, sel):
    r = await rect(s, sel)
    return (r[0] + r[2] / 2, r[1] + r[3] / 2)


async def hide_chrome(s):
    await s.ev("['#bd-card','#bd-toast','#bd-tip'].forEach(q=>{const e=document.querySelector(q);if(e)e.style.display='none'})")


async def bscr(s, uid, pin):
    r = await s.ev(f"(()=>{{const p=__builder.stage.pinScreen({uid},{J(pin)});return p?JSON.stringify([p.x,p.y]):null}})()")
    return json.loads(r)


async def pin_id(s, uid, name):
    return await s.ev(f"(()=>{{const b=__builder;const pl=b.circuit.parts.find(p=>p.uid=={uid});return b.P.get(pl.id).pins.find(q=>q.id=={J(name)}||q.name=={J(name)}).id}})()")


async def plug(s, uid, pin, bb, hole):
    """Drag part uid with the mouse until its pin is over a breadboard hole (the Builder plugs it in on release)."""
    await s.ev(f"__builder.select({{kind:'part',id:{uid}}})"); await asyncio.sleep(.3)
    a, h = await bscr(s, uid, pin), await bscr(s, bb, hole)
    c = json.loads(await s.ev(f"(()=>{{const p=__builder.stage.partScreen({uid});return JSON.stringify([p.x,p.y])}})()"))
    await s.sdrag(c[0], c[1], c[0] + h[0] - a[0], c[1] + h[1] - a[1], speed=1.5)
    await asyncio.sleep(.25)


async def wire(s, ua, pa, ub, pb):
    pa, pb = await pin_id(s, ua, pa), await pin_id(s, ub, pb)
    a, b = await bscr(s, ua, pa), await bscr(s, ub, pb)
    await s.sclick(*a, hold=.06)
    await s.mv(b[0] - 3, b[1] - 3, speed=1.6); await s.mv(*b, speed=1.6); await asyncio.sleep(.2)
    await s.mouse("mousePressed", *b); await asyncio.sleep(.06); await s.mouse("mouseReleased", *b); await asyncio.sleep(.35)


async def zoom_stage(s, f, move_to=None, secs=.9):
    """Ease the Builder camera closer by factor f (optionally re-centering on a world point)."""
    await s.ev(f"""new Promise(done=>{{const h=__builder.stage.simHost(),c=h.camera,t=h.controls.target,p0=c.position.clone(),t0=t.clone();
      const off=p0.clone().sub(t0).multiplyScalar(1/{f});const t1=t0.clone();const t0ms=performance.now();
      (function f(){{const u=Math.min(1,(performance.now()-t0ms)/{secs * 1000});const e=u*u*(3-2*u);
        t.copy(t0).lerp(t1,e);c.position.copy(t.clone().add(p0.clone().sub(t0).lerp(off,e)));h.controls.update();u<1?requestAnimationFrame(f):done(1)}})()}})""")


async def say(s, n, html):
    await s.caption(n, html)


# ------------------------------------------------------------------------------------------------ scenes
async def scene_part(s):
    """Rotate the Uno, zoom, tap a pin; the pin card shows what it does."""
    await s.viewport(W, H)
    await s.goto("components/arduino-uno-r3/", ready="!document.getElementById('loading')", timeout=90); await asyncio.sleep(2)
    await s.overlay(); await asyncio.sleep(.3)
    await s.start(); await asyncio.sleep(.5)
    await say(s, 1, "Drag to <i>rotate</i> any board in 3D")
    await s.mv(560, 440); await asyncio.sleep(.2)
    await s.wheel(640, 400, -200, 2); await asyncio.sleep(.2)
    await s.sdrag(480, 560, 760, 556, speed=.8)
    await s.sdrag(760, 560, 560, 560, speed=.8)
    await asyncio.sleep(.5)
    await say(s, 2, "Tap a pin to see <i>what it does</i>")
    # a pin label that is on screen, spelled out (not a collapsed dot) and not under the info card
    pick = await s.ev("""(()=>{const c=[...document.querySelectorAll('.pl:not(.dot)')].map(e=>({n:e.textContent,r:e.getBoundingClientRect()})).filter(o=>o.r.left>250&&o.r.left<830&&o.r.top>230&&o.r.top<560&&/^(D\\d+|A\\d|5V|3V3)$/.test(o.n));
      pick=c.find(o=>o.n==='D8')||c.find(o=>/^D\\d/.test(o.n))||c[0];return pick?JSON.stringify([pick.n,pick.r.left+pick.r.width/2,pick.r.top+pick.r.height/2]):null})()""")
    print("  pin:", pick)
    n, x, y = json.loads(pick)
    await s.sclick(x, y)
    await asyncio.sleep(2.6)
    return await s.stop()


async def scene_build(s):
    """Builder: parts from the palette onto a breadboard, wires with a failing check and then a passing one, compile and run."""
    await s.viewport(W, H)
    await s.goto("build/?add=breadboard-half,arduino-uno-r3", timeout=90); await asyncio.sleep(2.2)
    await s.ev("localStorage.clear()")
    await s.overlay(); await hide_chrome(s)
    await s.ev("__builder.stage.fit('top')"); await asyncio.sleep(.5)
    await s.start(); await asyncio.sleep(.4)
    await say(s, 2, "Add parts, drop them on a <i>breadboard</i>")
    s.mark("add")
    q = await center(s, "#q")
    for query, pid in [("led", "led-5mm"), ("resistor", "resistor"), ("push", "push-button")]:
        await s.sclick(*q)
        await s.ev("(()=>{const q=document.querySelector('#q');q.value='';q.dispatchEvent(new Event('input',{bubbles:true}))})()")
        await s.type(query, .05); await s.wait(f"!!document.querySelector('[data-add={pid}]')", 8); await asyncio.sleep(.25)
        await s.ev(f"document.querySelector('[data-add={pid}]').scrollIntoView({{block:'nearest'}})"); await asyncio.sleep(.25)
        b = await center(s, f"[data-add={pid}]")
        await s.sclick(b[0] + 60, b[1])          # the + button sits at the right end of the row
        await asyncio.sleep(.3)
    await s.ev("__builder.select(null); __builder.stage.fit('top')"); await asyncio.sleep(.5)
    await zoom_stage(s, 1.45)
    s.mark("plug")
    await plug(s, 3, "A", 1, "d10")
    await plug(s, 4, "L1", 1, "b10")
    await s.ev("__builder.select({kind:'part',id:5})"); await asyncio.sleep(.2)
    await s.sclick(*await center(s, "#b-rot"))
    await plug(s, 5, "1a", 1, "e22")
    await s.ev("__builder.select(null)"); await asyncio.sleep(.3)
    await zoom_stage(s, 1.08, secs=.6)
    s.mark("wire")
    await say(s, 3, "Wire pins: every wire is <i>checked</i>")
    await s.sclick(*await center(s, "#t-wire")); await asyncio.sleep(.2)
    await wire(s, 2, "D8", 1, "a10")                     # straight into the LED: no resistor in the way
    s.mark("warn0"); await asyncio.sleep(1.6); s.mark("warn1")      # the Checks tab shows the problem
    await s.sclick(*await center(s, "#b-undo")); await asyncio.sleep(.4)
    await wire(s, 2, "D8", 1, "a14")                     # through the resistor instead
    s.mark("pass0"); await asyncio.sleep(1.2); s.mark("pass1")
    await wire(s, 1, "a9", 2, "GND")
    await wire(s, 2, "D2", 1, "a22")
    await wire(s, 1, "a20", 2, "GND")
    await asyncio.sleep(.8)
    s.mark("run")
    # ---- run
    await say(s, 4, "Compile in the browser, <i>run it in 3D</i>")
    await s.sclick(*await center(s, "[data-tab=run]"))
    await s.wait("!!document.querySelector('.ced textarea')", 20); await asyncio.sleep(.5)
    blink = "void setup() {\n  pinMode(8, OUTPUT);\n  pinMode(2, INPUT_PULLUP);\n}\n\nvoid loop() {\n  digitalWrite(8, HIGH);   // LED on\n  delay(250);\n  digitalWrite(8, LOW);    // LED off\n  delay(250);\n}\n"
    await s.ev(f"(()=>{{const t=document.querySelector('.ced textarea');t.value={J(blink)};t.dispatchEvent(new Event('input',{{bubbles:true}}))}})()")
    await asyncio.sleep(1.0)
    b = await s.ev("(()=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent==='Compile & run');b.scrollIntoView({block:'nearest'});const r=b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    await s.sclick(*b)
    t_click = s.frames[-1][0] if s.frames else 0
    await s.wait("!!window.iotRun", 120)
    for _ in range(80):
        if await s.ev("[...window.iotRun.sim.parts.values()].some(p=>p.id==='led-5mm'&&p.state.b>0.2)"): break
        await asyncio.sleep(.1)
    t_ready = s.frames[-1][0]; s.mark("ready")
    s.cuts = [(t_click + 1.6, t_ready - .3)]             # skip most of the compile wait
    await hide_chrome(s)
    # tilt the camera to a 3D view while the LED blinks
    await s.mv(560, 620)
    await s.sdrag(560, 650, 560, 590, speed=.8)
    await zoom_stage(s, 1.15, secs=.8)
    await asyncio.sleep(2.2)
    fr = await s.stop()
    if s.cuts and s.cuts[0][1] > s.cuts[0][0]: fr = D.cut(fr, *s.cuts[0])
    m = s.marks; print("  marks", {k: round(v, 1) for k, v in m.items()}, "raw end", round(fr[-1][0], 1))
    return D.retime(fr, [(m["add"], m["plug"], 5.0), (m["plug"], m["wire"], 4.5), (m["wire"], m["warn0"], 2.2), (m["warn0"], m["warn1"], 1.0),
                         (m["warn1"], m["pass0"], 2.2), (m["pass0"], m["pass1"], 1.0), (m["pass1"], m["run"], 4.5), (m["run"], m["ready"], 2.6)])


async def boot(s, pid, wait=2.5):
    await ts.boot_sim(s, pid, wait)
    await s.overlay()
    await s.ev("document.querySelectorAll('header.bar,.subnav,.wview .note').forEach(e=>e.style.display='none')")
    await ts.scroll_to(s, ".w3d", 0)


async def scene_oled(s):
    await s.viewport(W, H)
    await boot(s, "bme280-oled-weather", 3)
    # frame the OLED: aim the orbit at it and move in
    await s.ev("""(()=>{const h=iotSim.host,T=h.THREE;const k=[...iotSim.sim.parts.entries()].find(([k,p])=>/oled|ssd1306/i.test(p.id));
      const o=k&&h.rootOf(k[0]);if(!o)return;const w=new T.Vector3();o.getWorldPosition(w);const c=h.camera,t=h.controls.target;
      const off=c.position.clone().sub(t).multiplyScalar(.5);t.lerp(w,.85);c.position.copy(t).add(off);h.controls.update()})()""")
    await asyncio.sleep(.6)
    await s.start(); await asyncio.sleep(.5)
    await say(s, 5, "Simulate whole projects: <i>real code</i> drives the OLED")
    await asyncio.sleep(.5)
    r = await rect(s, "input[type=range]")
    ym = r[1] + r[3] / 2
    x0 = r[0] + 8 + (r[2] - 16) * float(await s.ev("(()=>{const e=document.querySelector('input[type=range]');return (e.value-e.min)/(e.max-e.min)})()"))
    await s.sdrag(x0, ym, r[0] + 8 + (r[2] - 16) * .86, ym, speed=.6)       # warm the sensor: the OLED text follows
    await asyncio.sleep(3.2)
    return await s.stop()


async def scene_servo(s):
    await s.viewport(W, H)
    await boot(s, "servo-sweep-pot", 2.5)
    await s.ev("(()=>{const h=iotSim.host;h.camera.position.lerp(h.controls.target,.16);h.controls.update()})()")
    await s.start(); await asyncio.sleep(.3)
    await say(s, 5, "Turn the knob, the <i>servo follows</i>")
    r = await rect(s, "input[type=range]")
    def tx(f): return r[0] + 8 + (r[2] - 16) * f
    ym = r[1] + r[3] / 2
    await s.sdrag(tx(.5), ym, tx(.12), ym, speed=.9); await asyncio.sleep(.8)
    await s.sdrag(tx(.12), ym, tx(.9), ym, speed=.5); await asyncio.sleep(.8)
    return await s.stop()


END = """<!doctype html><html><head><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;1,9..144,400;1,9..144,500&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap">
<style>html,body{margin:0;width:1280px;height:720px;background:#09090b;color:#ece7dd;overflow:hidden;font-family:Inter,sans-serif}
.g{position:absolute;left:50%%;top:46%%;width:900px;height:900px;margin:-450px;border-radius:50%%;background:radial-gradient(closest-side,rgba(201,164,92,.17),transparent 70%%)}
.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.c>*{opacity:0;transform:translateY(14px);animation:in .7s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes in{to{opacity:1;transform:none}}
.b{display:flex;align-items:center;gap:16px;font:italic 500 34px/1 Fraunces,serif;animation-delay:.1s}.b svg{width:38px;height:38px}
h1{font:italic 400 112px/1 Fraunces,serif;color:#c9a45c;margin:34px 0 8px;letter-spacing:-.015em;animation-delay:.3s}h1 span{color:#ece7dd}
p{font:400 24px/1.4 Inter,sans-serif;color:#a39e94;margin:14px 0 0;animation-delay:.55s}
.u{font:500 28px/1 'JetBrains Mono',Consolas,monospace;color:#e2c387;margin-top:46px;padding:16px 28px;border:1px solid rgba(201,164,92,.5);border-radius:999px;background:rgba(15,15,18,.9);animation-delay:.85s;letter-spacing:.01em}
.s{font:500 15px/1 'JetBrains Mono',Consolas,monospace;color:#6d695f;margin-top:26px;letter-spacing:.06em;animation-delay:1.1s}.s b{color:#c9a45c;font-weight:500}</style></head>
<body><div class=g></div><div class=c><div class=b><svg viewBox="0 0 24 24" fill=none stroke="#c9a45c" stroke-width=1.4><rect x=6 y=6 width=12 height=12 rx=2 /><path d="M9 6V3M12 6V3M15 6V3M9 21v-3M12 21v-3M15 21v-3M6 9H3M6 12H3M6 15H3M21 9h-3M21 12h-3M21 15h-3"/><circle cx=12 cy=12 r=2.2 fill="#c9a45c" stroke=none /></svg>IoT Visualized</div>
<h1>Every pin,<br><span>in 3D.</span></h1><p>Build, wire and simulate circuits in your browser. Free.</p>
<div class=u>jsa-masterchief.github.io/iot-visualized</div>
<div class=s><b>%(parts)s</b> PARTS &nbsp;&middot;&nbsp; <b>%(pins)s</b> PINS EXPLAINED &nbsp;&middot;&nbsp; <b>%(projects)s</b> PROJECTS</div></div></body></html>"""


async def scene_end(s):
    st = og_card.site_stats()
    p = ROOT / "site" / "_end_tmp.html"
    p.write_text(END % {"parts": f"{st['parts']:,}", "pins": f"{st['pins']:,}", "projects": st["projects"]}, encoding="utf-8")
    try:
        await s.viewport(W, H)
        await s.cmd("Page.navigate", url=f"{s.base}/_end_tmp.html")
        await s.wait("document.readyState==='complete'", 30); await s.wait("document.fonts.status==='loaded'", 30)
        await s.start(); await asyncio.sleep(2.8)
        return await s.stop()
    finally:
        p.unlink(missing_ok=True)


SCENES = {"part": scene_part, "build": scene_build, "oled": scene_oled, "servo": scene_servo, "end": scene_end}
SPEED = {"part": 1.5, "build": 1.0, "oled": 1.35, "servo": 1.15, "end": 1.0}


# ------------------------------------------------------------------------------------------------ assembly
def speed_up(frames, k):
    return [(t / k, d) for t, d in frames] if k != 1 else frames


def load(name):
    return pickle.loads((CACHE / f"{name}.pkl").read_bytes())


def dec(b):
    return Image.open(io.BytesIO(b)).convert("RGB")


def assemble(names=("part", "build", "oled", "servo", "end"), xf=8):
    """Resample each scene to FPS, cross-dissolve neighbours over xf frames, return the list of PIL images."""
    scenes = [[dec(b) if False else b for b in D.resample(speed_up(load(n), SPEED[n]), FPS)] for n in names]
    out, tail = [], None
    for k, sc in enumerate(scenes):
        sc = list(sc)
        if k == 0:
            out += [Image.blend(Image.new("RGB", (W, H), (9, 9, 11)), dec(b), (i + 1) / 10) for i, b in enumerate(sc[:10])] + [dec(b) for b in sc[10:-xf]]
        else:
            for i in range(xf):
                out.append(Image.blend(dec(prev_tail[i]), dec(sc[i]), (i + 1) / (xf + 1)))
            out += [dec(b) for b in sc[xf:-xf]] if k < len(scenes) - 1 else [dec(b) for b in sc[xf:]]
        prev_tail = sc[-xf:]
    return out, scenes


def ffmpeg(*a):
    subprocess.run([FF, "-y", "-loglevel", "error", *map(str, a)], check=True)


def write_frames(imgs, d):
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for i, im in enumerate(imgs):
        im.save(d / f"{i:05d}.jpg", "JPEG", quality=94, subsampling=0)


def encode(frames_dir, base, gif_w, gif_fps, mp4=None, webm=None, mp4_crf=23, max_colors=256):
    fr = frames_dir / "%05d.jpg"
    if mp4: ffmpeg("-framerate", FPS, "-i", fr, "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", mp4_crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4)
    if webm: ffmpeg("-framerate", FPS, "-i", fr, "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", 34, "-pix_fmt", "yuv420p", "-row-mt", "1", webm)
    pal = frames_dir / "pal.png"
    vf = f"fps={gif_fps},scale={gif_w}:-1:flags=lanczos"
    ffmpeg("-framerate", FPS, "-i", fr, "-vf", f"{vf},palettegen=max_colors={max_colors}:stats_mode=diff", pal)
    ffmpeg("-framerate", FPS, "-i", fr, "-i", pal, "-lavfi", f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", "-loop", 0, base)


async def record(names):
    CACHE.mkdir(parents=True, exist_ok=True)
    async with D.Rec(W, H) as s:
        for n in names:
            print("scene", n)
            s.cuts = []
            fr = await SCENES[n](s)
            (CACHE / f"{n}.pkl").write_bytes(pickle.dumps(fr))
            print(f"  {n}: {len(fr)} frames, {fr[-1][0]:.1f}s")
            for l in s.logs[-4:]: print("  log:", l)
            s.logs.clear()


# (scene, from s, to s) in each scene's own output time; played back to back with short dissolves, the last blending into the first
LOOP = [("part", 3.0, 5.4), ("build", 8.2, 11.6), ("build", 18.4, 21.2)]


def deliver():
    names = ("part", "build", "oled", "servo", "end")
    imgs, scenes = assemble(names)
    work = Path(tempfile.gettempdir()) / "iot-demo-frames"
    KIT.mkdir(parents=True, exist_ok=True)
    write_frames(imgs, work)
    print(f"demo: {len(imgs)} frames = {len(imgs) / FPS:.1f}s")
    ffmpeg("-framerate", FPS, "-i", work / "%05d.jpg", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", 22, "-pix_fmt", "yuv420p", "-movflags", "+faststart", KIT / "demo.mp4")
    for fps, colors in [(12, 256), (10, 256), (10, 128), (8, 128)]:
        encode(work, KIT / "demo.gif", 720, fps, max_colors=colors)
        if (KIT / "demo.gif").stat().st_size <= 8_000_000: break
    # ---- loop for the README
    by = dict(zip(names, scenes))
    xf = 7
    segs = [by[n][int(a * FPS):int(b * FPS)] for n, a, b in LOOP]
    out = [dec(b) for b in segs[0]]
    for sg in segs[1:]:
        for i in range(xf): out[-xf + i] = Image.blend(out[-xf + i], dec(sg[i]), (i + 1) / (xf + 1))
        out += [dec(b) for b in sg[xf:]]
    for i in range(xf): out[-xf + i] = Image.blend(out[-xf + i], out[i], (i + 1) / (xf + 1))
    out = out[xf:]
    print(f"loop: {len(out)} frames = {len(out) / FPS:.1f}s")
    lw = Path(tempfile.gettempdir()) / "iot-demo-loop"
    write_frames(out, lw)
    for w, fps, colors in [(720, 12, 192), (640, 12, 160), (640, 10, 128), (560, 10, 128)]:
        encode(lw, ASSETS / "demo-loop.gif", w, fps, max_colors=colors)
        if (ASSETS / "demo-loop.gif").stat().st_size <= 4_000_000: break
    ffmpeg("-framerate", FPS, "-i", lw / "%05d.jpg", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", 24, "-pix_fmt", "yuv420p", "-movflags", "+faststart", ASSETS / "demo-loop.mp4")
    ffmpeg("-framerate", FPS, "-i", lw / "%05d.jpg", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", 36, "-pix_fmt", "yuv420p", "-row-mt", "1", ASSETS / "demo-loop.webm")
    for f in (KIT / "demo.mp4", KIT / "demo.gif", ASSETS / "demo-loop.gif", ASSETS / "demo-loop.mp4", ASSETS / "demo-loop.webm"):
        print(f"  {f}  {f.stat().st_size / 1e6:.2f} MB")
    for f in ("demo-loop.gif", "demo-loop.mp4", "demo-loop.webm"): shutil.copy2(ASSETS / f, KIT / f)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if "--assemble" not in sys.argv:
        asyncio.run(record(args or list(SCENES)))
    if "--no-deliver" not in sys.argv: deliver()


if __name__ == "__main__":
    main()
