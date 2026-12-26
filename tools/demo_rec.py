"""Screen-recording helpers for tools/demo_video.py: a CDP session that records Page.startScreencast frames with timestamps,
draws a visible cursor and a caption bar in the page, and resamples the frames to a constant frame rate."""
import asyncio, base64, io, json, sys, time
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tool_shots as ts

OVERLAY = r"""
(() => {
  if (window.__ov) return; window.__ov = 1;
  const st = document.createElement('style');
  st.textContent = `
  #dv-cur{position:fixed;left:0;top:0;width:30px;height:30px;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 2px 3px rgba(0,0,0,.65))}
  #dv-cur svg{display:block;transform-origin:3px 3px;transition:transform .1s}
  #dv-cur.dn svg{transform:scale(.82)}
  #dv-cur::after{content:"";position:absolute;left:-12px;top:-12px;width:28px;height:28px;border-radius:50%;border:2px solid #e2c387;opacity:0;transform:scale(.3)}
  #dv-cur.dn::after{animation:dvr .5s ease-out}
  @keyframes dvr{0%{opacity:.95;transform:scale(.3)}100%{opacity:0;transform:scale(1.6)}}
  #dv-cap{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(14px);z-index:2147483646;pointer-events:none;opacity:0;
    display:flex;align-items:center;gap:14px;padding:12px 22px 12px 14px;border-radius:999px;background:rgba(15,15,18,.94);
    border:1px solid rgba(201,164,92,.45);box-shadow:0 10px 36px rgba(0,0,0,.6);color:#ece7dd;font:500 19px/1.2 Inter,system-ui,sans-serif;
    transition:opacity .35s,transform .35s;white-space:nowrap}
  #dv-cap.on{opacity:1;transform:translateX(-50%)}
  #dv-cap b{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#c9a45c;color:#09090b;font:600 15px/1 'JetBrains Mono',Consolas,monospace}
  #dv-cap i{font:italic 500 22px/1 Fraunces,Georgia,serif;color:#e2c387}`;
  document.head.appendChild(st);
  const c = document.createElement('div'); c.id = 'dv-cur'; c.style.transform = 'translate(-100px,-100px)';
  c.innerHTML = '<svg width="26" height="26" viewBox="0 0 26 26"><path d="M3 2.5v18l5-4.4 3.6 8 3.4-1.5-3.6-7.7 6.6-.2z" fill="#ece7dd" stroke="#09090b" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  const k = document.createElement('div'); k.id = 'dv-cap';
  document.body.append(c, k);
  let dn = false;
  const mv = (x, y) => { c.style.transform = `translate(${x}px,${y}px)`; };
  addEventListener('mousemove', e => mv(e.clientX, e.clientY), true);
  addEventListener('mousedown', e => { dn = true; c.classList.add('dn'); mv(e.clientX, e.clientY); }, true);
  addEventListener('mouseup', e => { dn = false; c.classList.remove('dn'); mv(e.clientX, e.clientY); }, true);
  window.__cap = (n, html) => { if (!html) { k.classList.remove('on'); return; } k.innerHTML = `<b>${n}</b><span>${html}</span>`; k.classList.add('on'); };
})()
"""


class Rec(ts.Session):
    """ts.Session plus screencast recording. frames: list of (seconds, jpeg bytes)."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.frames, self.recording, self.t0 = [], False, 0.0
        self.marks = {}

    async def _read(self):
        async for m in self.ws:
            r = json.loads(m)
            if "id" in r and r["id"] in self.pending:
                self.pending.pop(r["id"]).set_result(r)
            elif r.get("method") == "Page.screencastFrame":
                p = r["params"]
                if self.recording:
                    self.frames.append((time.perf_counter() - self.t0, base64.b64decode(p["data"])))
                asyncio.ensure_future(self.cmd("Page.screencastFrameAck", sessionId=p["sessionId"]))
            elif r.get("method") == "Runtime.exceptionThrown":
                self.logs.append("EXC " + str(r["params"]["exceptionDetails"].get("exception", {}).get("description", ""))[:300])

    async def start(self):
        self.frames, self.t0, self.recording = [], time.perf_counter(), True
        await self.cmd("Page.startScreencast", format="jpeg", quality=92, maxWidth=self.w, maxHeight=self.h, everyNthFrame=1)

    async def stop(self):
        end = time.perf_counter() - self.t0
        self.recording = False
        try: await self.cmd("Page.stopScreencast")
        except Exception: pass
        if self.frames: self.frames.append((end, self.frames[-1][1]))      # hold the last picture to the moment recording stopped
        return self.frames

    def mark(self, name):
        self.marks[name] = time.perf_counter() - self.t0

    async def overlay(self):
        await self.ev(OVERLAY)

    async def caption(self, n, html):
        await self.ev(f"window.__cap&&window.__cap({json.dumps(n)},{json.dumps(html)})")

    cur = (640, 360)

    async def mv(self, x, y, buttons=0, speed=1.0):
        """Move the pointer from where it is to (x, y) along an eased path (about 700 px/s)."""
        x0, y0 = self.cur
        d = ((x - x0) ** 2 + (y - y0) ** 2) ** .5
        steps = max(6, min(60, int(d / 14 / speed)))
        for i in range(1, steps + 1):
            u = i / steps; u = u * u * (3 - 2 * u)
            await self.mouse("mouseMoved", x0 + (x - x0) * u, y0 + (y - y0) * u, buttons); await asyncio.sleep(.016)
        self.cur = (x, y)

    async def sclick(self, x, y, hold=.1):
        await self.mv(x, y); await asyncio.sleep(.12)
        await self.mouse("mousePressed", x, y); await asyncio.sleep(hold); await self.mouse("mouseReleased", x, y); await asyncio.sleep(.25)

    async def sdrag(self, x1, y1, x2, y2, speed=1.0):
        await self.mv(x1, y1); await asyncio.sleep(.1)
        await self.mouse("mousePressed", x1, y1); await asyncio.sleep(.08)
        await self.mv(x2, y2, buttons=1, speed=speed)
        await self.mouse("mouseReleased", x2, y2); await asyncio.sleep(.2)

    async def wheel(self, x, y, dy, n=1):
        for _ in range(n):
            await self.cmd("Input.dispatchMouseEvent", type="mouseWheel", x=x, y=y, deltaX=0, deltaY=dy); await asyncio.sleep(.07)

    async def type(self, text, dt=.06):
        for ch in text:
            await self.cmd("Input.dispatchKeyEvent", type="keyDown", text=ch, key=ch); await self.cmd("Input.dispatchKeyEvent", type="keyUp", key=ch); await asyncio.sleep(dt)


def cut(frames, a, b):
    """Drop the recorded time range [a, b) and close the gap."""
    out = []
    for t, d in frames:
        if a <= t < b: continue
        out.append((t - (b - a) if t >= b else t, d))
    return out


def retime(frames, segs):
    """segs: [(a, b, k)] raw-time ranges played k times faster (k > 1) or slower; everything else at 1x. Frames keep their order."""
    segs = sorted(segs)
    def f(t):
        out, last = 0.0, 0.0
        for a, b, k in segs:
            if t <= a: break
            out += a - last; seg_end = min(t, b); out += (seg_end - a) / k; last = seg_end
            if t < b: return out
        return out + (t - last)
    return [(f(t), d) for t, d in frames]


def resample(frames, fps=30, t_end=None):
    """Hold each frame until the next one arrives; return a list of jpeg bytes, one per 1/fps."""
    if not frames: return []
    t_end = t_end or frames[-1][0] + .3
    out, i, n = [], 0, int((t_end - frames[0][0]) * fps)
    for k in range(n):
        t = frames[0][0] + k / fps
        while i + 1 < len(frames) and frames[i + 1][0] <= t: i += 1
        out.append(frames[i][1])
    return out
