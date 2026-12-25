"""Build every component's 3D model with Blender, one at a time.

    python tools/build_models.py               # all components
    python tools/build_models.py hc-sr04 dht22  # just these

Each components/<id>/build.py is run headless and writes site/components/<id>/model.glb.
Set BLENDER to the blender executable if it is not in the default place.
"""
import os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "tools" / "blender"
DEFAULT = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
BLENDER = os.environ.get("BLENDER") or (DEFAULT if Path(DEFAULT).exists() else "blender")


def build(cid):
    script = ROOT / "components" / cid / "build.py"
    out = ROOT / "site" / "components" / cid / "model.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=str(KIT))
    t = time.time()
    # -t caps Blender's threads (default 2, BLENDER_THREADS to change) so a rebuild does not pin every core
    r = subprocess.run([BLENDER, "--background", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "2"),
                        "--python-use-system-env",
                        "--python", str(script), "--", str(out)],
                       env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not out.exists() or "Traceback" in r.stdout + r.stderr:
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(f"FAILED: {cid}")
    print(f"  {cid:<18} {out.stat().st_size / 1024:7.0f} KB  {time.time() - t:5.1f} s")


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(p.name for p in (ROOT / "components").iterdir() if (p / "build.py").exists())
    print(f"building {len(ids)} model(s) with {BLENDER}")
    for cid in ids:
        build(cid)
