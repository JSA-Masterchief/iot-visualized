"""Build every component's 3D model with Blender, one at a time.

    python tools/build_models.py               # all components
    python tools/build_models.py hc-sr04 dht22  # just these

Each components/<id>/build.py is run headless and writes site/components/<id>/model.glb, which is then compressed
with tools/compress_models.mjs (EXT_meshopt_compression, 3-6x smaller; needs node and the packages it names).
Set BLENDER to the blender executable if it is not in the default place. NO_COMPRESS=1 keeps the raw export.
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
    if not os.environ.get("NO_COMPRESS"):
        for i in range(0, len(ids), 200):          # keep the command line short on Windows
            r = subprocess.run(["node", str(ROOT / "tools" / "compress_models.mjs"), "--verify", *ids[i:i + 200]])
            if r.returncode:
                sys.exit("FAILED: compress_models.mjs")
