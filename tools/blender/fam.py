"""Part families built on kit.py, so a new part's build.py is a few lines.

Every family puts a pin anchor (P__<id>) for each pin and part anchors (C__<id>) where asked.
Geometry rules come from KiCad's standard footprints (named in each function).
"""
import math
import kit

P = None


def _p():
    global P
    if P is None:
        P = kit.palette()
    return P


def chip_text(s, size, x, y, z, rot=0.0):
    return kit.text(s, size, x, y, z, kit.mat("chip_ink", (0.62, 0.62, 0.6), 0, .6), rot)


# ------------------------------------------------------------------ DIP
def dip(pins, label, sub="", wide=False, part="die", part_text_z=None):
    """Dual in-line package, 2.54 mm pitch, rows 7.62 mm (or 15.24 mm) apart.
    KiCad Package_DIP DIP-n_W7.62mm: pin 1 top-left, numbering down the left then up the right.
    `pins` is the list of pin ids in pin-number order."""
    p = _p()
    n = len(pins)
    half = n // 2
    row = 15.24 if wide else 7.62
    bw = row - 1.27                                 # body width (6.35 for 300 mil)
    L = half * 2.54
    y0 = (half - 1) * 2.54 / 2                      # pin 1 y
    kit.box("body", bw, L, 3.3, 0, 0, 0.5, p["ic"], 0.25)
    kit.cyl("notch", 0.8, 0.03, 0, L / 2 - 0.6, 3.79, kit.mat("notch_dark", (0.005, 0.005, 0.006), 0, .9), 24)
    kit.cyl("pin1_dot", 0.45, 0.04, -bw / 2 + 1.0, y0, 3.8, kit.mat("dot", (0.2, 0.2, 0.2), 0, .5), 16)
    chip_text(label, 1.25 if n <= 8 else 1.5, 0, 0, 3.81, 1.5708)
    if sub:
        chip_text(sub, 0.8, 1.6 if n > 8 else 1.4, 0, 3.81, 1.5708)
    for i, pid in enumerate(pins):
        if i < half:
            x, y, out = -row / 2, y0 - i * 2.54, -1
        else:
            x, y, out = row / 2, -y0 + (i - half) * 2.54, 1
        kit.box("leg_top", 1.3, 0.5, 0.25, x - out * 0.45, y, 1.6, p["tin"])
        kit.box("leg_shoulder", 0.25, 1.5, 1.6, x, y, -0.1, p["tin"])
        kit.box("leg", 0.25, 0.5, 3.4, x, y, -3.4, p["tin"])
        kit.pin_anchor(pid, x + out * (2.6 if i % 2 == 0 else 6.2), y, 1.0)
    kit.part_anchor(part, 0, 0, part_text_z or 5.0)
    kit.part_anchor("notch", 0, L / 2 + 0.2, 4.4)


# ------------------------------------------------------------------ TO-220
def to220(pins, label, part="die", tab_hole=True, pitch=2.54):
    """TO-220 vertical, 2.54 mm lead pitch (KiCad TO-220-3_Vertical; TO-220-5_Vertical uses pitch=1.7); pins left to right."""
    p = _p()
    kit.box("body", 10.0, 4.4, 9.0, 0, 0, 0, p["ic"], 0.15)
    tab = kit.box("tab", 10.0, 1.3, 6.5, 0, 1.55, 9.0, p["steel"], 0.1)
    if tab_hole:
        h = kit.cyl("hole", 1.85, 4, 0, 1.55, 12.3, p["steel"], 32, axis="Y")
        b = tab.modifiers.new("h", "BOOLEAN"); b.object = h; b.operation = "DIFFERENCE"
        kit.bpy.context.view_layer.objects.active = tab
        kit.bpy.ops.object.modifier_apply(modifier="h")
        kit.bpy.data.objects.remove(h)
    t = chip_text(label, 1.2, 0, -2.25, 5.5); t.rotation_euler[0] = 1.5708
    kit.part_anchor("tab", 0, 2.4, 13.5)
    kit.part_anchor(part, 0, -2.6, 3.0)
    for i, pid in enumerate(pins):
        x = (i - (len(pins) - 1) / 2) * pitch
        kit.box("lead_w", min(1.4, pitch * 0.6), 0.5, 2.0, x, 0, -2.0, p["tin"])
        kit.box("lead", 0.8, 0.5, 11.0, x, 0, -13.0, p["tin"])
        kit.pin_anchor(pid, x, 0, -14.5 - (3.0 if i % 2 == 1 else 0))


# ------------------------------------------------------------------ TO-92
def to92(pins, label, part="die"):
    """TO-92 inline, 1.27 mm lead pitch (KiCad TO-92_Inline); flat face toward -Y, pin 1 on the left."""
    p = _p()
    kit.to92("body", 0.0, 0.0, p["ic"], p["tin"], label)
    kit.part_anchor(part, 0, 0.8, 5.6)
    for i, pid in enumerate(pins):
        kit.pin_anchor(pid, -1.27 + i * 1.27, 0, -13.5 - (2.5 if i == 1 else 0))


# ------------------------------------------------------------------ breakout / module boards
def board(w, h, t=1.6, colour=(0.02, 0.02, 0.025), holes=(), hole_r=1.25, name="pcb"):
    """A rectangular PCB, bottom at z=0, with round holes and tinned rings."""
    p = _p()
    pcb = kit.box(name, w, h, t, 0, 0, 0, kit.mat(f"pcb_{colour}", colour, 0, .5), 0.0)
    for (x, y) in holes:
        kit.drill(pcb, hole_r, x, y)
        kit.torus("hole_ring", hole_r + 0.35, 0.16, x, y, t, p["tin"])
    return pcb


def header_row(pins, x0, y, t=1.6, pitch=2.54, direction="x", label_side=-1, silk=True, pins_down=True, label_text=None):
    """A row of 0.1 in header pins starting at (x0, y) along +X (or -Y), anchors offset to label_side.
    label_text maps pin id -> silkscreen text (defaults to the id before any _suffix)."""
    p = _p()
    for i, pid in enumerate(pins):
        if direction == "x":
            x, yy = x0 + i * pitch, y
        else:
            x, yy = x0, y - i * pitch
        kit.cyl("pad", 0.85, 0.04, x, yy, t, p["gold"], 20)
        kit.male_pin(f"hdr{i}", x, yy, t, p["gold"], p["plastic"], below=pins_down)
        stag = 3.0 if i % 2 == 0 else 6.2
        if direction == "x":
            kit.pin_anchor(pid, x, yy + label_side * stag, t + 0.8)
        else:
            kit.pin_anchor(pid, x + label_side * stag, yy, t + 0.8)
        if silk:
            txt = (label_text or {}).get(pid, pid.split("_")[0])
            if direction == "x":
                kit.text(txt, 0.62, x, yy - label_side * 2.0, t + 0.02, p["silk"], 1.5708)
            else:
                kit.text(txt, 0.62, x - label_side * 2.2, yy, t + 0.02, p["silk"])


def smd_chip(name, w, h, d, x, y, t=1.6, legs="qfn", label=None, part=None):
    """A surface-mount chip sitting on a board: qfn (pads around), soic (gull legs on two sides), lga (none)."""
    p = _p()
    kit.box(name, w, h, d, x, y, t, p["ic"], 0.05)
    if legs == "soic":
        n = max(2, int(h / 1.27))
        for k in range(n):
            yy = y - (n - 1) * 1.27 / 2 + k * 1.27
            for s in (-1, 1):
                kit.box("gull", 1.0, 0.42, 0.2, x + s * (w / 2 + 0.4), yy, t, p["tin"])
    elif legs == "qfn":
        n = max(2, int(min(w, h) / 0.65) - 1)
        for k in range(n):
            o = -(n - 1) * 0.65 / 2 + k * 0.65
            for s in (-1, 1):
                kit.box("qpad", 0.3, 0.5, 0.05, x + o, y + s * (h / 2 + 0.1), t, p["tin"])
                kit.box("qpad", 0.5, 0.3, 0.05, x + s * (w / 2 + 0.1), y + o, t, p["tin"])
    if label:
        chip_text(label, min(w, h) * 0.22, x, y, t + d + 0.01)
    if part:
        kit.part_anchor(part, x, y, t + d + 1.2)


def passive_smd(x, y, t=1.6, rot=0, kind="r"):
    p = _p()
    w, h = (1.6, 0.8) if rot == 0 else (0.8, 1.6)
    kit.box("smd", w, h, 0.5, x, y, t, p["ceramic"] if kind == "c" else p["ic"], 0.04)


def board_label(s, x, y, size=1.3, t=1.6, rot=0.0):
    return kit.text(s, size, x, y, t + 0.02, _p()["silk"], rot)


# ------------------------------------------------------------------ boards from Eagle geometry
def eagle_board(g, colour=(0.02, 0.02, 0.025), t=1.6, main=None, parts_at=None):
    """Build a breakout from geometry extracted by tools/eagle.py (embedded in build.py as `g`).
    g: width, height, holes[{x,y,drill}], header[{x,y,id,label}], other_th[{x,y}], smd[{name,value,package,pads[{x,y,dx,dy}]}]
    main: element name of the main chip (gets its value printed on top).
    parts_at: {part_id: element_name} -> part anchors on those elements."""
    p = _p()
    board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]], hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
    for e in g["smd"]:
        pads = e["pads"]
        if not pads:
            continue
        xs = [q["x"] for q in pads]; ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx[e["name"]] = (mx, my)
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t, kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if "TERMBLOCK" in pk:
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            if name.startswith("LED") or "LED" in pk or "CHIPLED" in pk:
                m = kit.mat("led_smd", (0.9, 0.9, 0.85), 0, .3)
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
            if e["name"] == main and e.get("value"):
                chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    hdr = g["header"]
    horiz = (max(h["x"] for h in hdr) - min(h["x"] for h in hdr)) >= (max(h["y"] for h in hdr) - min(h["y"] for h in hdr))
    edge = sum(h["y"] if horiz else h["x"] for h in hdr) / len(hdr)
    out = -1 if edge < 0 else 1
    for i, h in enumerate(hdr):
        kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
        kit.male_pin(f"h{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
        st = 3.0 if i % 2 == 0 else 6.2
        if horiz:
            kit.pin_anchor(h["id"], h["x"], h["y"] + out * st, t + 0.8)
        else:
            kit.pin_anchor(h["id"], h["x"] + out * st, h["y"], t + 0.8)
    for pid, ename in (parts_at or {}).items():
        x, y = cx.get(ename, (0, 0))
        kit.part_anchor(pid, x, y, t + 2.2)
