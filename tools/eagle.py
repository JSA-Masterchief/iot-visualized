"""Read board geometry from an Eagle .brd file (Adafruit and SparkFun publish theirs).

    python tools/eagle.py <file.brd>

Prints the board outline size, mounting holes, and every header's pads with the nearest
silkscreen label, in board millimetres with the origin at the outline's centre.
"""
import json
import math
import sys
import xml.etree.ElementTree as ET


def _rot(rot):
    if not rot:
        return 0.0, False
    mirror = "M" in rot
    ang = float(rot.replace("M", "").replace("S", "").replace("R", "") or 0)
    return ang, mirror


def read(path):
    root = ET.parse(path).getroot()
    board = root.find(".//board")
    plain = board.find("plain")
    xs, ys = [], []
    for w in plain.iter("wire"):
        if w.get("layer") == "20":
            xs += [float(w.get("x1")), float(w.get("x2"))]
            ys += [float(w.get("y1")), float(w.get("y2"))]
    for c in plain.iter("circle"):
        if c.get("layer") == "20":
            x, y, r = float(c.get("x")), float(c.get("y")), float(c.get("radius"))
            xs += [x - r, x + r]; ys += [y - r, y + r]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    W, H = max(xs) - min(xs), max(ys) - min(ys)
    texts = []
    for t in plain.iter("text"):
        if t.get("layer") in ("21", "25", "51"):
            texts.append((float(t.get("x")) - cx, float(t.get("y")) - cy, (t.text or "").strip()))
    holes = [(float(h.get("x")) - cx, float(h.get("y")) - cy, float(h.get("drill"))) for h in plain.iter("hole")]
    # library packages
    pkgs = {}
    for lib in board.iter("library"):
        for p in lib.iter("package"):
            pkgs[(lib.get("name"), p.get("name"))] = p
    elements = []
    for e in board.find("elements"):
        pkg = pkgs.get((e.get("library"), e.get("package")))
        ex, ey = float(e.get("x")) - cx, float(e.get("y")) - cy
        ang, mirror = _rot(e.get("rot"))
        a = math.radians(ang)
        pads = []
        if pkg is not None:
            for pd in pkg.iter("pad"):
                px, py = float(pd.get("x")), float(pd.get("y"))
                if mirror:
                    px = -px
                rx, ry = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
                pads.append(dict(name=pd.get("name"), x=round(ex + rx, 3), y=round(ey + ry, 3), drill=float(pd.get("drill", 0))))
            for sm in pkg.iter("smd"):
                px, py = float(sm.get("x")), float(sm.get("y"))
                dx, dy = float(sm.get("dx")), float(sm.get("dy"))
                srot = math.radians(_rot(sm.get("rot"))[0])
                if mirror:
                    px = -px
                rx, ry = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
                turn = abs(math.sin(a + srot)) > 0.5
                pads.append(dict(name=sm.get("name"), x=round(ex + rx, 3), y=round(ey + ry, 3), drill=0.0,
                                 dx=round(dy if turn else dx, 3), dy=round(dx if turn else dy, 3)))
            for hl in pkg.iter("hole"):
                holes.append((ex, ey, float(hl.get("drill"))))
            if "MOUNT" in (e.get("package") or "").upper():
                d0 = max([float(pd.get("drill", 0)) for pd in pkg.iter("pad")] + [float(h.get("drill")) for h in pkg.iter("hole")] + [0])
                if d0 and not list(pkg.iter("hole")):
                    holes.append((ex, ey, d0))
        mirrored_bottom = mirror
        elements.append(dict(name=e.get("name"), value=e.get("value"), package=e.get("package"), x=round(ex, 3), y=round(ey, 3), rot=e.get("rot"),
                             bottom=bool(pkg is not None and mirror), pads=pads))
    # header pads get silkscreen labels: the texts lying along the header row, sorted along it,
    # matched to the pads in the same order (labels are often staggered in two rows)
    for el in elements:
        th = [p for p in el["pads"] if p["drill"] > 0]
        if len(th) < 2:
            continue
        horiz = (max(p["x"] for p in th) - min(p["x"] for p in th)) >= (max(p["y"] for p in th) - min(p["y"] for p in th))
        a, b = ("x", "y") if horiz else ("y", "x")
        row = sum(p[b] for p in th) / len(th)
        lo, hi = min(p[a] for p in th) - 2.5, max(p[a] for p in th) + 2.5
        cand = []
        for (tx, ty, s) in texts:
            if chr(10) in s or not s or len(s) > 8:
                continue
            ta, tb = (tx, ty) if horiz else (ty, tx)
            if lo <= ta <= hi and abs(tb - row) < 4.5:
                cand.append((ta, s))
        order = sorted(th, key=lambda p: p[a])
        cand.sort()
        el["label_match"] = len(cand) == len(order)
        if len(cand) == len(order):
            for p, (_, s) in zip(order, cand):
                p["label"] = s
    return dict(width=round(W, 3), height=round(H, 3),
                holes=[dict(x=round(x, 3), y=round(y, 3), drill=d) for x, y, d in holes],
                elements=elements, texts=[dict(x=round(x, 2), y=round(y, 2), text=s) for x, y, s in texts])


if __name__ == "__main__":
    d = read(sys.argv[1])
    print(f"board {d['width']} x {d['height']} mm")
    print("holes", d["holes"])
    for el in d["elements"]:
        th = [p for p in el["pads"] if p["drill"] > 0]
        if len(th) >= 2:
            print(el["name"], el["package"], "labels ok" if el.get("label_match") else "LABELS?", [(p["name"], p["x"], p["y"], p.get("label")) for p in th])
    big = [e for e in d["elements"] if not e["pads"] or all(p["drill"] == 0 for p in e["pads"])]
    print("smd parts:", [(e["name"], e["value"], e["package"], e["x"], e["y"]) for e in big][:30])
