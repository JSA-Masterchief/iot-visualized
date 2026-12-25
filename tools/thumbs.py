"""Render gallery thumbnails (and optional page screenshots) with headless Edge or Chrome.

    python tools/thumbs.py                       # site/components/<id>/thumb.webp for every part
    python tools/thumbs.py --shot URL OUT W H    # one screenshot of any page, once it has loaded

Needs: pip install websockets pillow
"""
import asyncio, base64, functools, http.server, io, json, os, shutil, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

import websockets
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BROWSERS = [os.environ.get("BROWSER", ""), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium"]
def _free_port():
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


PORT_DBG = _free_port()   # one per process, so parallel captures never share a browser


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}"


async def capture(jobs, transparent=False):
    exe = next(b for b in BROWSERS if b and Path(b).exists())
    prof = tempfile.mkdtemp()
    p = subprocess.Popen([exe, "--headless=new", f"--remote-debugging-port={PORT_DBG}", f"--user-data-dir={prof}",
                          "--enable-unsafe-swiftshader", "--hide-scrollbars", "about:blank"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(80):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT_DBG}/json")); break
            except Exception:
                time.sleep(.25)
        ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]
        async with websockets.connect(ws_url, max_size=100_000_000) as ws:
            n = 0

            async def cmd(m, **pa):
                nonlocal n
                n += 1; i = n
                await ws.send(json.dumps({"id": i, "method": m, "params": pa}))
                while True:
                    r = json.loads(await asyncio.wait_for(ws.recv(), 60))   # a dead browser must not hang the run
                    if r.get("id") == i:
                        return r.get("result", {})

            if transparent:
                await cmd("Emulation.setDefaultBackgroundColorOverride", color=dict(r=0, g=0, b=0, a=0))
            for url, out, w, h, ready, full in jobs:
                await cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=w < 700)
                await cmd("Page.navigate", url=url)
                for _ in range(160):
                    await asyncio.sleep(.25)
                    r = await cmd("Runtime.evaluate", expression=ready, returnByValue=True)
                    if r.get("result", {}).get("value"):
                        break
                else:
                    print("  timeout:", url)
                await asyncio.sleep(1.2)
                args = dict(format="png")
                if full:
                    m = await cmd("Page.getLayoutMetrics")
                    hh = int(m["cssContentSize"]["height"])
                    args.update(captureBeyondViewport=True, clip=dict(x=0, y=0, width=w, height=hh, scale=1))
                r = await cmd("Page.captureScreenshot", **args)
                img = Image.open(io.BytesIO(base64.b64decode(r["data"])))
                if str(out).endswith(".webp"):
                    (img if transparent else img.convert("RGB")).save(out, "WEBP", quality=82, method=6)
                else:
                    img.save(out)
                print(f"  {out}  {Path(out).stat().st_size // 1024} KB")
    finally:
        p.kill(); time.sleep(1); shutil.rmtree(prof, ignore_errors=True)


def main():
    srv, base = serve()
    try:
        if "--shot" in sys.argv:
            i = sys.argv.index("--shot")
            path, out, w, h = sys.argv[i + 1], sys.argv[i + 2], int(sys.argv[i + 3]), int(sys.argv[i + 4])
            full = "--full" in sys.argv
            ready = "!document.getElementById('loading') && document.fonts.status==='loaded'"
            if "components/" not in path:
                ready = "document.fonts.status==='loaded' && [...document.images].every(i=>i.complete)"
            asyncio.run(capture([(f"{base}/{path}", out, w, h, ready, full)]))
            return
        ids = sorted(p.name for p in (SITE / "components").iterdir() if (p / "model.glb").exists())
        only = [a for a in sys.argv[1:] if not a.startswith("-")]      # thumbs.py id1 id2 ... renders just those
        if only:
            ids = [i for i in ids if i in only]
        jobs = [(f"{base}/components/{c}/?thumb", SITE / "components" / c / "thumb.webp", 800, 600, "document.title==='ready'", False) for c in ids]
        for i in range(0, len(jobs), 80):               # a fresh browser every 80 pages: long runs wear the GPU process out
            asyncio.run(capture(jobs[i:i + 80]))
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
