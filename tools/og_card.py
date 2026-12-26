"""Render the social preview cards (site/assets/og.png 1200x630, plus 1200x675 and 1080x1080 variants for X and Instagram/LinkedIn).

    python tools/og_card.py                      # writes site/assets/og.png and, if the folder exists, the variants beside the launch kit media
    python tools/og_card.py --out some/folder    # variants (og-x.png, og-square.png) go here too

The card is an HTML template (below) filled from the live data: the part, pin, wire and source counts come from components/*/component.json
and the project count from projects/, so it never goes stale. The right side is a real screenshot of a project running in the 3D simulator
(site/assets/tools/simulate-1600.webp, made by tools/tool_shots.py). Rendered with headless Edge/Chrome through the DevTools protocol.
Needs: pip install websockets pillow
"""
import asyncio, base64, io, json, sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tool_shots as ts

ROOT = Path(__file__).resolve().parent.parent
SHOT = ROOT / "site" / "assets" / "tools" / "simulate-1600.webp"
KIT = Path(r"C:\Users\Admin\Desktop\iot-launch-kit\media")


def site_stats():
    comps = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "components").glob("*/component.json"))]
    return dict(parts=len(comps), pins=sum(len(c["pins"]) for c in comps), wires=sum(len(c.get("wiring", [])) for c in comps),
                sources=sum(len(c["sources"]) for c in comps), projects=len([p for p in (ROOT / "projects").iterdir() if p.is_dir()]))


def shot_data_url():
    """The simulator screenshot without its control bar, as a JPEG data URL."""
    im = Image.open(SHOT).convert("RGB").crop((70, 0, 1530, 880))
    b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


CSS = """
:root{--bg:#09090b;--panel:#0f0f12;--ink:#ece7dd;--ink2:#a39e94;--ink3:#6d695f;--brass:#c9a45c;--brass2:#e2c387;--line:rgba(236,231,221,.12)}
*{box-sizing:border-box;margin:0}
html,body{width:%(W)dpx;height:%(H)dpx;background:var(--bg);color:var(--ink);font:400 16px/1.5 Inter,system-ui,sans-serif;overflow:hidden}
.card{position:relative;width:%(W)dpx;height:%(H)dpx;display:flex;flex-direction:%(DIR)s;overflow:hidden}
.card::before{content:"";position:absolute;left:-180px;top:-220px;width:760px;height:760px;border-radius:50%%;background:radial-gradient(closest-side,rgba(201,164,92,.16),transparent 70%%)}
.card::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,transparent 0 31px,rgba(236,231,221,.022) 31px 32px),repeating-linear-gradient(90deg,transparent 0 31px,rgba(236,231,221,.022) 31px 32px);mask-image:radial-gradient(ellipse at 70%% 40%%,#000,transparent 75%%);-webkit-mask-image:radial-gradient(ellipse at 70%% 40%%,#000,transparent 75%%)}
.txt{position:relative;z-index:2;flex:%(TXTFLEX)s;padding:%(PAD)s;display:flex;flex-direction:column;justify-content:%(JUST)s}
.brand{display:flex;align-items:center;gap:14px;font:italic 500 %(BRAND)dpx/1 Fraunces,Georgia,serif;color:var(--ink)}
.brand svg{width:%(LOGO)dpx;height:%(LOGO)dpx}
h1{font:italic 400 %(H1)dpx/1.0 Fraunces,Georgia,serif;letter-spacing:-.015em;color:var(--brass);margin:%(H1M)s}
h1 span{color:var(--ink);display:block}
p.sub{font:400 %(SUB)dpx/1.45 Inter,system-ui,sans-serif;color:var(--ink2);max-width:%(SUBW)dpx}
p.sub b{color:var(--ink);font-weight:500}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin-top:%(STM)dpx}
.stats span{font:500 %(ST)dpx/1 'JetBrains Mono',Consolas,monospace;color:var(--ink2);border:1px solid var(--line);background:rgba(15,15,18,.8);border-radius:999px;padding:9px 15px;letter-spacing:.01em}
.stats b{color:var(--brass2);font-weight:500}
.url{font:500 %(URL)dpx/1 'JetBrains Mono',Consolas,monospace;color:var(--brass2);letter-spacing:.02em;margin-top:%(URLM)dpx}
.url i{font-style:normal;color:var(--ink3)}
.shot{position:relative;z-index:2;flex:%(SHOTFLEX)s;%(SHOTPOS)s}
.frame{position:absolute;%(FRAME)s;border-radius:16px;overflow:hidden;border:1px solid rgba(201,164,92,.5);background:#000;
  box-shadow:0 0 0 6px rgba(15,15,18,.9),0 0 0 7px var(--line),0 34px 80px rgba(0,0,0,.7),0 0 120px rgba(201,164,92,.14)}
.frame .bar{height:30px;background:#141418;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:7px;padding:0 13px}
.frame .bar i{width:9px;height:9px;border-radius:50%%;background:#2a2a30}
.frame .bar em{margin-left:10px;font:500 11px/1 'JetBrains Mono',Consolas,monospace;color:var(--ink3);font-style:normal;letter-spacing:.04em}
.frame img{display:block;width:100%%;height:calc(100%% - 30px);object-fit:cover;object-position:%(OBJ)s}
"""

HTML = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;1,9..144,400;1,9..144,500&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap">
<style>%(CSS)s</style></head><body><div class="card">
<div class="txt"><div><div class="brand"><svg viewBox="0 0 24 24" fill="none" stroke="#c9a45c" stroke-width="1.4"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 6V3M12 6V3M15 6V3M9 21v-3M12 21v-3M15 21v-3M6 9H3M6 12H3M6 15H3M21 9h-3M21 12h-3M21 15h-3"/><circle cx="12" cy="12" r="2.2" fill="#c9a45c" stroke="none"/></svg>IoT Visualized</div>
<h1>Every pin,<span>in 3D.</span></h1>
<p class="sub">Build and simulate circuits <b>in your browser</b>: wire real parts, get every mistake flagged, compile and run the code. Free, nothing to install.</p></div>
<div><div class="stats"><span><b>%(parts)s</b> parts</span><span><b>%(pins)s</b> pins explained</span><span><b>%(projects)s</b> projects</span></div>
<div class="url">jsa-masterchief.github.io<i>/iot-visualized</i></div></div></div>
<div class="shot"><div class="frame"><div class="bar"><i></i><i></i><i></i><em>Weather on an OLED &middot; running in 3D</em></div><img src="%(IMG)s"></div></div>
</div></body></html>"""

LAYOUTS = {
    "og": dict(W=1200, H=630, DIR="row", TXTFLEX="0 0 560px", PAD="52px 0 50px 56px", JUST="space-between", BRAND=26, LOGO=28, H1=88, H1M="30px 0 22px", SUB=20, SUBW=470,
               STM=0, ST=13, URL=16, URLM=18, SHOTFLEX="1", SHOTPOS="", FRAME="left:0;top:70px;width:584px;height:490px", OBJ="38% 40%"),
    "x": dict(W=1200, H=675, DIR="row", TXTFLEX="0 0 560px", PAD="58px 0 54px 56px", JUST="space-between", BRAND=26, LOGO=28, H1=90, H1M="34px 0 24px", SUB=20, SUBW=470,
              STM=0, ST=13, URL=16, URLM=18, SHOTFLEX="1", SHOTPOS="", FRAME="left:0;top:92px;width:584px;height:490px", OBJ="38% 40%"),
    "square": dict(W=1080, H=1080, DIR="column", TXTFLEX="0 0 auto", PAD="64px 70px 0 70px", JUST="flex-start", BRAND=30, LOGO=32, H1=100, H1M="34px 0 22px", SUB=25, SUBW=900,
                   STM=36, ST=15, URL=18, URLM=22, SHOTFLEX="1", SHOTPOS="", FRAME="left:70px;right:70px;top:50px;bottom:66px", OBJ="42% 80%"),
}


def page(kind, stats, img):
    L = dict(LAYOUTS[kind])
    d = {**L, **stats, "parts": f"{stats['parts']:,}", "pins": f"{stats['pins']:,}", "projects": f"{stats['projects']:,}", "IMG": img}
    return HTML % {**d, "CSS": CSS % d}


async def render(s, kind, stats, img, path):
    L = LAYOUTS[kind]
    await s.viewport(L["W"], L["H"])
    html = page(kind, stats, img)
    tmp = ROOT / "site" / "_og_tmp.html"          # served by Session's local server so Google Fonts load over https
    tmp.write_text(html, encoding="utf-8")
    try:
        await s.cmd("Page.navigate", url=f"{s.base}/_og_tmp.html")
        await s.wait("document.readyState==='complete'", 30)
        await s.wait("document.fonts.status==='loaded'", 30)
        await s.ev("document.fonts.ready.then(()=>1)")
        await s.wait("[...document.images].every(i=>i.complete)", 30); await asyncio.sleep(.8)
        im = await s.png()
    finally:
        tmp.unlink(missing_ok=True)
    im = im.convert("RGB")
    if path.suffix == ".png":
        q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) if False else im
        im.save(path, "PNG", optimize=True)
        if path.stat().st_size > 300_000:       # photographic screenshot: a 128-colour palette keeps it under 300 KB
            im.quantize(colors=200, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(path, "PNG", optimize=True)
    print(f"  {path}  {path.stat().st_size // 1024} KB  {im.size}")


async def main():
    args = sys.argv[1:]
    out = Path(args[args.index("--out") + 1]) if "--out" in args else (KIT if KIT.exists() else None)
    stats, img = site_stats(), shot_data_url()
    print(stats)
    async with ts.Session() as s:
        await render(s, "og", stats, img, ROOT / "site" / "assets" / "og.png")
        if out:
            out.mkdir(parents=True, exist_ok=True)
            await render(s, "og", stats, img, out / "og.png")
            await render(s, "x", stats, img, out / "og-x-1200x675.png")
            await render(s, "square", stats, img, out / "og-square-1080.png")


if __name__ == "__main__":
    asyncio.run(main())
