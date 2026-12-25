"""Major (large) components of an Eagle .brd: USB receptacles, microSD sockets, terminal blocks, display glass,
electret mics, coin cell holders, JST battery connectors, LED digit displays, RF modules and so on.

The Adafruit generators only draw pads and small boxes. They call `extract(brd_path, d)` (d = eagle.read(...)) to
get one dict per big component, store the list as g["big"], and the build.py HELPER calls `eagle_big(g, t, p)`
(source text in DRAW_SRC below, shared by every generator) to draw them sitting on the board top `t`.

The footprint (x, y, w, h, rot) comes from the Eagle package: the bounding box of the package's top silkscreen
(layer 21), documentation (51) and pads, rotated and mirrored like the element. Heights are standard datasheet
body heights per kind (see KINDS); they are not in the .brd.
"""
import math
import re
import xml.etree.ElementTree as ET

# (kind, package regex, body height mm, where the height comes from). Footprints come from the Eagle package outline.
KINDS = [
    ("mic", r"ELECTRET", 4.5, "electret capsule 9.7 mm dia (Eagle package name), height typical ~4.5-6 mm: approximate"),
    ("mic", r"SPK0415", 1.0, "Knowles SPK0415HM4H MEMS mic, ~1 mm tall: typical"),
    ("usb", r"USB_HOST", 5.6, "USB-A receptacle body height 5.6 mm (USB 2.0 connector standard)"),
    ("usb", r"USB_C", 3.2, "USB-C receptacle 8.94 x 7.35 x 3.2 mm (CUSB31-CFM2AX footprint)"),
    ("usb", r"UCONN", 2.6, "micro-B SMT receptacle ~2.6 mm tall: typical"),
    ("microsd", r"MICROSD", 1.85, "push-push microSD socket ~14 x 15 x 1.85 mm: typical"),
    ("term", r"TERMBLOCK_508", 10.0, "5.08 mm pitch PCB screw terminal ~10 mm: typical"),
    ("term", r"TERMBLOCK", 8.5, "3.5 mm pitch PCB screw terminal ~8.5 mm: typical"),
    ("display", r"UG-2832", 1.2, "UG-2832HSWEG02 0.91in OLED glass 30 x 11.5 x 1.2 mm, active area 22.38 x 5.58 mm"),
    ("display", r"EINK", 1.2, "e-paper panel ~1.2 mm glass plus film: approximate"),
    ("display", r"TFT_2\.83", 3.5, "2.8in TFT module incl. backlight ~3.5 mm: approximate"),
    ("display", r"TFT_", 1.6, "small TFT panel ~1.6 mm: approximate"),
    ("coin", r"^CR1220", 3.5, "CR1220 holder ~3.5 mm: approximate"),
    ("jstph", r"^JSTPH2", 6.0, "JST PH 2-pin connector ~6 mm: typical"),
    ("segment", r"SEGMENT_BL-Q120A", 8.0, "1.2in 4-digit LED display ~8 mm: approximate"),
    ("segment", r"SEGMENT-BL-Q56C43", 7.0, "0.56in 4-digit LED display ~7 mm: approximate"),
    ("segment", r"SEGMENT_BICOL_BL-M12A883XX", 8.5, "1.2in 8x8 LED matrix ~8.5 mm: approximate"),
    ("segment", r"SEGMENT_BL-M07C881UR", 6.0, "0.8in 8x8 LED matrix ~6 mm: approximate"),
    ("segment", r"SEGMENT_", 6.0, "LED display body ~6 mm: approximate"),
    ("rfmod", r"RFMHCW", 2.5, "RFM69/RFM9x module ~2.5 mm: typical"),
    ("rfmod", r"GPS_PA1010D", 2.7, "PA1010D module ~2.7 mm: typical"),
    ("rfmod", r"FGPMMOPA6H", 4.7, "FGPMMOPA6H module with ceramic patch ~4.7 mm: approximate"),
    ("rfmod", r"MDBT50", 2.2, "MDBT50 module ~2.2 mm: typical"),
    ("rfmod", r"ESP32-PICO-MINI|ESP32-S2-MINI", 2.4, "ESP32 MINI module ~2.4 mm shield: typical"),
    ("trimpot", r"TRIMPOT", 2.0, "SMD trimmer ~2 mm: approximate"),
    ("electro", r"PANASONIC_D", 5.4, "Panasonic D case 6.3 mm dia x 5.4 mm"),
    ("crystal", r"CRYSTAL_8X3\.8", 3.8, "8 x 3.8 mm cylindrical watch crystal"),
    ("ufl", r"^U\.FL$", 1.25, "u.FL receptacle 3 x 3 x 1.25 mm"),
]


def kind_of(package):
    pk = (package or "").upper()
    for k, rx, hh, src in KINDS:
        if re.search(rx, pk):
            return k, hh
    return None, 0


def _rot(rot):
    if not rot:
        return 0.0, False
    return float(rot.replace("M", "").replace("S", "").replace("R", "") or 0), "M" in rot


def _outline(pkg):
    """bbox (x0, y0, x1, y1) of the package silkscreen/documentation/pads, in package coordinates."""
    xs, ys = [], []
    for w in pkg.iter("wire"):
        if w.get("layer") in ("21", "51"):
            xs += [float(w.get("x1")), float(w.get("x2"))]
            ys += [float(w.get("y1")), float(w.get("y2"))]
    for r in pkg.iter("rectangle"):
        if r.get("layer") in ("21", "51"):
            xs += [float(r.get("x1")), float(r.get("x2"))]
            ys += [float(r.get("y1")), float(r.get("y2"))]
    for c in pkg.iter("circle"):
        if c.get("layer") in ("21", "51"):
            x, y, rr = float(c.get("x")), float(c.get("y")), float(c.get("radius"))
            xs += [x - rr, x + rr]
            ys += [y - rr, y + rr]
    for pd in pkg.iter("pad"):
        xs.append(float(pd.get("x")))
        ys.append(float(pd.get("y")))
    for sm in pkg.iter("smd"):
        xs.append(float(sm.get("x")))
        ys.append(float(sm.get("y")))
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def extract(path, d):
    """List of big components of the board: dict(name, kind, package, value, x, y, w, h, rot, bottom).
    x, y, w, h are the centre and size of the outline box in board coordinates (origin at the board centre, as
    in eagle.read); the corresponding element is d['elements'][i] with the same name."""
    root = ET.parse(path).getroot()
    board = root.find(".//board")
    pkgs = {}
    for lib in board.iter("library"):
        for p in lib.iter("package"):
            pkgs[(lib.get("name"), p.get("name"))] = p
    pos = {e["name"]: e for e in d["elements"]}
    out = []
    for e in board.find("elements"):
        k, hh = kind_of(e.get("package"))
        if not k:
            continue
        el = pos.get(e.get("name"))
        if el is None:
            continue
        pkg = pkgs.get((e.get("library"), e.get("package")))
        if pkg is None:
            continue
        bb = _outline(pkg)
        if bb is None:
            continue
        ang, mirror = _rot(e.get("rot"))
        a = math.radians(-ang if mirror else ang)     # Eagle measures the angle of bottom-side parts from below
        pts = []
        for (px, py) in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])):
            if mirror:
                px = -px
            pts.append((el["x"] + px * math.cos(a) - py * math.sin(a), el["y"] + px * math.sin(a) + py * math.cos(a)))
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        out.append(dict(name=e.get("name"), kind=k, package=e.get("package"), value=e.get("value") or "",
                        x=round((min(xs) + max(xs)) / 2, 3), y=round((min(ys) + max(ys)) / 2, 3),
                        w=round(max(xs) - min(xs), 3), h=round(max(ys) - min(ys), 3), d=hh, bottom=bool(mirror)))
    for b in out:
        _refine(b, d)
    return out


def _refine(b, d):
    """Footprint tweaks where the Eagle outline is larger than the real body."""
    pk = b["package"].upper()
    if b["kind"] == "microsd":
        # the outline includes the card overhang; the push-push socket body is ~15 mm long. Keep the inner end.
        horiz = b["w"] >= b["h"]
        L = b["w"] if horiz else b["h"]
        if L > 15.0:
            c = b["x"] if horiz else b["y"]
            inner = c + L / 2 if c < 0 else c - L / 2        # the end of the outline nearer the board centre
            nc = inner - 7.5 if c < 0 else inner + 7.5
            if horiz:
                b["x"], b["w"] = round(nc, 3), 15.0
            else:
                b["y"], b["h"] = round(nc, 3), 15.0
    if b["kind"] in ("display", "segment"):
        b["w"], b["h"] = min(b["w"], d["width"]), min(b["h"], d["height"])    # the outline's silkscreen margin may exceed the board
    if "UG-2832" in pk:
        b["w"], b["h"] = 30.0, 11.5
        b["active"] = [22.38, 5.58]





def _src(package):
    pk = (package or "").upper()
    for k, rx, hh, src in KINDS:
        if re.search(rx, pk):
            return src
    return ""


def wrap_emit(emit):
    """emit() wrapper: adds the big-component sentence to model_notes and, when a display/LED display sits on
    the bottom layer, views the model from below so the thumbnail shows it."""
    import ast

    def emit2(cid, build, data, *a, **kw):
        m = re.search(r"^g = (\{.*\})$", build, re.M)
        big = ast.literal_eval(m.group(1)).get("big", []) if m else []
        if big:
            seen = {}
            for b in big:
                seen.setdefault(b["package"], (b["kind"], b.get("bottom"), _src(b["package"])))
            parts = "; ".join(f"{pkg} ({'bottom layer, drawn under the board' if bot else 'top layer'}): {src}"
                              for pkg, (k, bot, src) in seen.items())
            data["model_notes"] = data["model_notes"].replace(
                "Component bodies are simplified boxes sized to their pads.",
                "Small component bodies are simplified boxes sized to their pads.")
            data["model_notes"] += (" Large components are drawn as boxes/cylinders on the Eagle package outline (footprint "
                                    "and position from the Eagle file, body height from the datasheet value or typical "
                                    "size named here, not from the Eagle file): " + parts + ".")
            if any(b.get("bottom") and (b["kind"] in ("display", "segment") or "ELECTRET" in b["package"].upper()) for b in big):
                data["model_notes"] += (" The Eagle file puts the display (or microphone capsule) on the bottom layer, so the model is turned over "
                                        "(that side up): the chips are on the underside and the header pins still point down out of the back.")
        return emit(cid, build, data, *a, **kw)
    return emit2


# Source text of the drawing function; every generator pastes it into the build.py helper.
HELPER = '''
import math
import kit, fam


def eagle_big(g, t, p):
    """Major components from the Eagle package outlines (x, y, w, h = footprint box, mm; d = body height).
    The footprint is the Eagle package outline; the height is a standard datasheet body height per kind.
    Parts the Eagle file puts on the bottom layer hang under the board (z from -d to 0)."""
    steel = kit.mat("big_steel", (0.72, 0.73, 0.75), 0.9, 0.3)
    black = kit.mat("big_black", (0.02, 0.02, 0.025), 0.1, 0.35)
    glass = kit.mat("big_glass", (0.03, 0.035, 0.06), 0.3, 0.15)
    active = kit.mat("big_active", (0.20, 0.26, 0.40), 0.2, 0.2)
    paper = kit.mat("big_paper", (0.9, 0.88, 0.82), 0.0, 0.6)
    blue = kit.mat("big_term", (0.1, 0.35, 0.75), 0.0, 0.5)
    for b in g.get("big", []):
        k, x, y, w, h, d = b["kind"], b["x"], b["y"], b["w"], b["h"], b["d"]
        z0 = -d if b.get("bottom") else t
        face = z0 if b.get("bottom") else z0 + d
        if k == "usb":
            kit.box("usb", w, h, d, x, y, z0, steel, 0.3)
        elif k == "microsd":
            kit.box("microsd", w, h, d, x, y, z0, steel, 0.2)
        elif k == "term":
            n = max(1, int(round(max(w, h) / (5.08 if d > 9 else 3.5))))
            kit.box("term", w, h, d, x, y, z0, blue, 0.2)
            for i in range(n):
                off = (i - (n - 1) / 2) * (max(w, h) / n)
                sx, sy = (x + off, y) if w >= h else (x, y + off)
                kit.cyl("screw", min(w, h) * 0.22, 0.5, sx, sy, face - (0.5 if b.get("bottom") else 0), steel, 20)
        elif k == "display":
            kit.box("glass", w, h, d, x, y, z0, glass, 0.15)
            aw, ah = b.get("active") or [w * 0.84, h * 0.72]
            kit.box("active", aw, ah, 0.05, x, y, face - (0.05 if b.get("bottom") else 0), active)
        elif k == "mic":
            if "ELECTRET" in b["package"].upper():
                kit.cyl("mic", min(w, h) / 2, d, x, y, z0, steel, 32)
                kit.cyl("mic_mesh", min(w, h) / 2 * 0.8, 0.1, x, y, face - (0.1 if b.get("bottom") else 0), black, 32)
            else:
                kit.box("mems", w, h, d, x, y, z0, steel, 0.1)
        elif k == "coin":
            kit.box("holder", w, h, d, x, y, z0, steel, 0.4)
        elif k == "jstph":
            kit.box("jstph", w, h, d, x, y, z0, paper, 0.2)
        elif k == "segment":
            kit.box("segdisp", w, h, d, x, y, z0, black, 0.2)
            kit.box("segface", w * 0.9, h * 0.8, 0.05, x, y, face - (0.05 if b.get("bottom") else 0), glass)
        elif k == "rfmod":
            kit.box("module", w, h, d, x, y, z0, steel, 0.2)
            if b["name"] == g.get("main") and b.get("value"):
                fam.chip_text(b["value"][:10], min(w, h) * 0.12 + 0.3, x, y, face + 0.02)
        elif k == "trimpot":
            kit.box("trimpot", w, h, d, x, y, z0, kit.mat("big_trim", (0.1, 0.2, 0.6), 0, .5), 0.2)
        elif k == "electro":
            kit.cyl("electro", min(w, h) / 2, d, x, y, z0, kit.mat("big_electro", (0.55, 0.57, 0.6), 0.6, .4), 24)
        elif k == "crystal":
            kit.cyl("crystal", min(w, h) / 2, max(w, h), x - (max(w, h) / 2 if w >= h else 0), y - (0 if w >= h else max(w, h) / 2), z0 + min(w, h) / 2, steel, 24, axis="X" if w >= h else "Y")
        elif k == "ufl":
            kit.box("ufl", w, h, d, x, y, z0, steel, 0.1)


def flip_board(t):
    """Turn the whole model over (rotate 180 degrees about the Y axis through the board mid-plane). Anchors keep
    their height above the board face so labels stay readable; only their x is mirrored."""
    import bpy
    from mathutils import Matrix
    R = Matrix.Translation((0, 0, t / 2)) @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Translation((0, 0, -t / 2))
    for o in list(bpy.data.objects):
        if o.type == "EMPTY":
            o.location = (-o.location.x, o.location.y, o.location.z)
        else:
            o.matrix_world = R @ o.matrix_world


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more labelled header rows.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = fam._p()
    flip = any(b.get("bottom") and (b["kind"] in ("display", "segment") or "ELECTRET" in b["package"].upper()) for b in g.get("big", []))
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
    bigs = {b["name"] for b in g.get("big", []) if not b.get("bottom")}
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx[e["name"]] = (mx, my)
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if e["name"] in bigs:
            continue
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if "TERMBLOCK" in pk or "USB" in pk or "MICROSD" in pk:
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            if name.startswith("LED") or "LED" in pk:
                m = kit.mat("led_smd", (0.9, 0.9, 0.85), 0, .3)
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
            if e["name"] == g.get("main") and e.get("value"):
                fam.chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
    eagle_big(g, t, p)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"], below=not flip)   # flipped boards: drawn on the face that ends up underneath
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            if row["horiz"]:
                kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
            else:
                kit.pin_anchor(h["id"], h["x"] + row["out"] * st, h["y"], t + 0.8)
    for pid, ename in parts_at.items():
        x, y = cx.get(ename, (0.0, 0.0))
        kit.part_anchor(pid, x, y, t + 2.2)
    if flip:
        flip_board(t)
'''
