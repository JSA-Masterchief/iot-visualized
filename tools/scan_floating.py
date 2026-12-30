"""Find model parts that float: a mesh with empty space under it and nothing holding it up.

    python tools/scan_floating.py [id ...]          # all models, or just these
    python tools/scan_floating.py --json out.json

Run it on raw Blender exports (NO_COMPRESS=1 python tools/build_models.py <id>): compressed models store
quantized positions, so their accessor bounds are not in mm.
Reads each site/components/<id>/model.glb directly (glTF JSON + accessor bounds, no 3D library needed), works out
every mesh's world-space box, and reports meshes whose underside is more than GAP mm above the top of everything
directly beneath them and above the model's own floor. Thin decals (silk text, labels) are ignored, and so are
pin labels' anchors (they are empties, not meshes).
"""
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAP = 0.6          # mm of daylight under a part before we call it floating
SKIP = ("silk", "label", "text", "hole")


def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    # v' = q v q*
    ix, iy, iz, iw = w * vx + y * vz - z * vy, w * vy + z * vx - x * vz, w * vz + x * vy - y * vx, -x * vx - y * vy - z * vz
    return (ix * w + iw * -x + iy * -z - iz * -y, iy * w + iw * -y + iz * -x - ix * -z, iz * w + iw * -z + ix * -y - iy * -x)


def load(path):
    b = path.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n])


def boxes(gl):
    """[(name, (x0,y0,z0,x1,y1,z1))] for every mesh node, in world space (glTF is Y-up)."""
    out = []
    nodes = gl["nodes"]

    def walk(i, T, R, S):
        nd = nodes[i]
        t = nd.get("translation", [0, 0, 0]); r = nd.get("rotation", [0, 0, 0, 1]); s = nd.get("scale", [1, 1, 1])
        # compose parent * local
        st = tuple(S[k] * t[k] for k in range(3))
        wt = tuple(T[k] + qrot(R, st)[k] for k in range(3))
        wr = qmul(R, tuple(r))
        ws = tuple(S[k] * s[k] for k in range(3))
        if "mesh" in nd:
            lo, hi = [math.inf] * 3, [-math.inf] * 3
            for prim in gl["meshes"][nd["mesh"]]["primitives"]:
                acc = gl["accessors"][prim["attributes"]["POSITION"]]
                mn, mx = acc["min"], acc["max"]
                for cx in (mn[0], mx[0]):
                    for cy in (mn[1], mx[1]):
                        for cz in (mn[2], mx[2]):
                            v = qrot(wr, (cx * ws[0], cy * ws[1], cz * ws[2]))
                            for k in range(3):
                                p = v[k] + wt[k]
                                lo[k] = min(lo[k], p); hi[k] = max(hi[k], p)
            out.append((nd.get("name", ""), (*lo, *hi)))
        for c in nd.get("children", []):
            walk(c, wt, wr, ws)
    for root in gl["scenes"][gl.get("scene", 0)]["nodes"]:
        walk(root, (0, 0, 0), (0, 0, 0, 1), (1, 1, 1))
    return out


def floating(cid):
    p = ROOT / "site" / "components" / cid / "model.glb"
    if not p.exists():
        return None
    bx = [(n, b) for n, b in boxes(load(p)) if not n.lower().startswith(SKIP)]
    if not bx:
        return []
    floor = min(b[1] for _, b in bx)
    found = []
    for n, b in bx:
        x0, y0, z0, x1, y1, z1 = b
        if y0 - floor <= GAP or (y1 - y0) < 0.08:          # resting on the model's floor, or a flat decal
            continue
        support = -math.inf
        touching = False
        for m, c in bx:
            if c is b:
                continue
            ox = min(x1, c[3]) - max(x0, c[0]); oz = min(z1, c[5]) - max(z0, c[2])
            if ox <= 0.05 or oz <= 0.05:                     # not under it
                continue
            if c[1] <= y0 + 0.05 and c[4] >= y0 - GAP:       # something reaches up to its underside
                touching = True
                break
            if c[4] <= y0:
                support = max(support, c[4])
        if not touching:
            # also fine if it is held from the side or above (a part on a mast, a header pin in its socket)
            held = any(c is not b and min(x1, c[3]) - max(x0, c[0]) > -0.05 and min(z1, c[5]) - max(z0, c[2]) > -0.05
                       and min(y1, c[4]) - max(y0, c[1]) > -0.15 for _, c in bx)   # overlapping, or hung under a board
            if not held:
                gap = y0 - (support if support > -math.inf else floor)
                found.append((n, round(gap, 2)))
    return found


def main():
    argv = sys.argv[1:]
    if "--json" in argv:
        argv = argv[:argv.index("--json")] + argv[argv.index("--json") + 2:]
    args = [a for a in argv if not a.startswith("--")]
    ids = args or sorted(p.name for p in (ROOT / "site" / "components").iterdir() if (p / "model.glb").exists())
    report = {}
    for cid in ids:
        f = floating(cid)
        if f:
            report[cid] = f
    for cid, f in report.items():
        print(f"{cid}: " + ", ".join(f"{n} (+{g} mm)" for n, g in f[:6]) + (" ..." if len(f) > 6 else ""))
    print(f"\n{len(report)} of {len(ids)} models have floating parts")
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        Path(out).write_text(json.dumps(report, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
