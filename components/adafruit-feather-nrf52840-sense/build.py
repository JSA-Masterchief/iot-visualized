"""Feather nRF52840 Sense. Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit Feather nRF52840 Sense.brd (Adafruit-Feather-nRF52840-Sense-PCB). Header pads have no names in that file: each is named by its position, matched to Adafruit's pinout drawing (sources). The chip is a simplified box placed by eye (the nRF52840 is not a named element in the Eagle file). The USB port is a simplified box at the X1 connector."""

import math
import kit, fam


def eagle_rows(g, colour, anchored, t=1.6):
    """Breakout from Eagle geometry: outline, holes, SMD parts (boxes sized to pads), header pads.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = kit.palette()
    bigs = {b["name"] for b in g.get("big", []) if not b.get("bottom")}
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if e["name"] in bigs:
            continue
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
    eagle_big(g, t, p)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)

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


kit.start()
g = {'width': 50.8, 'height': 22.86, 'holes': [{'x': -25.4, 'y': -11.43, 'drill': 2.54}, {'x': -25.4, 'y': -11.43, 'drill': 2.54}, {'x': -20.955, 'y': 0.0, 'drill': 0.7}, {'x': -20.955, 'y': 0.0, 'drill': 0.7}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -19.05, 'y': -10.16, 'id': 'RST', 'label': 'RST'}, {'x': -16.51, 'y': -10.16, 'id': '3V', 'label': '3V'}, {'x': -13.97, 'y': -10.16, 'id': 'AREF', 'label': 'AREF'}, {'x': -11.43, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': -8.89, 'y': -10.16, 'id': 'A0', 'label': 'A0'}, {'x': -6.35, 'y': -10.16, 'id': 'A1', 'label': 'A1'}, {'x': -3.81, 'y': -10.16, 'id': 'A2', 'label': 'A2'}, {'x': -1.27, 'y': -10.16, 'id': 'A3', 'label': 'A3'}, {'x': 1.27, 'y': -10.16, 'id': 'A4', 'label': 'A4'}, {'x': 3.81, 'y': -10.16, 'id': 'A5', 'label': 'A5'}, {'x': 6.35, 'y': -10.16, 'id': 'SCK', 'label': 'SCK'}, {'x': 8.89, 'y': -10.16, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 11.43, 'y': -10.16, 'id': 'MISO', 'label': 'MISO'}, {'x': 13.97, 'y': -10.16, 'id': 'RX', 'label': 'RX'}, {'x': 16.51, 'y': -10.16, 'id': 'TX', 'label': 'TX'}, {'x': 19.05, 'y': -10.16, 'id': 'D2', 'label': 'D2'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -8.89, 'y': 10.16, 'id': 'VBAT', 'label': 'VBAT'}, {'x': -6.35, 'y': 10.16, 'id': 'EN', 'label': 'EN'}, {'x': -3.81, 'y': 10.16, 'id': 'VBUS', 'label': 'VBUS'}, {'x': -1.27, 'y': 10.16, 'id': 'D13', 'label': 'D13'}, {'x': 1.27, 'y': 10.16, 'id': 'D12', 'label': 'D12'}, {'x': 3.81, 'y': 10.16, 'id': 'D11', 'label': 'D11'}, {'x': 6.35, 'y': 10.16, 'id': 'D10', 'label': 'D10'}, {'x': 8.89, 'y': 10.16, 'id': 'D9', 'label': 'D9'}, {'x': 11.43, 'y': 10.16, 'id': 'D6', 'label': 'D6'}, {'x': 13.97, 'y': 10.16, 'id': 'D5', 'label': 'D5'}, {'x': 16.51, 'y': 10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 19.05, 'y': 10.16, 'id': 'SDA', 'label': 'SDA'}]}], 'other_th': [(-22.855, -3.6), (-22.855, 3.6), (-20.055, 3.3), (-20.055, -3.3)], 'smd': [{'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -12.25, 'y': -4.407, 'dx': 0.9, 'dy': 0.9}, {'x': -12.25, 'y': -6.007, 'dx': 0.9, 'dy': 0.9}, {'x': -16.35, 'y': -6.007, 'dx': 0.9, 'dy': 0.9}, {'x': -16.35, 'y': -4.407, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'U3', 'value': 'MCP73831T-2ACI/OT', 'package': 'SOT23-5', 'pads': [{'x': -9.312, 'y': -0.986, 'dx': 0.55, 'dy': 1.2}, {'x': -10.262, 'y': -0.986, 'dx': 0.55, 'dy': 1.2}, {'x': -11.212, 'y': -0.986, 'dx': 0.55, 'dy': 1.2}, {'x': -11.212, 'y': -3.586, 'dx': 0.55, 'dy': 1.2}, {'x': -9.312, 'y': -3.586, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'D3', 'value': 'ORANGE', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -22.267, 'y': -5.791, 'dx': 1.2, 'dy': 1.2}, {'x': -24.367, 'y': -5.791, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'U2', 'value': 'AP2112(3.3V)', 'package': 'SOT23-5', 'pads': [{'x': -5.667, 'y': 3.256, 'dx': 0.55, 'dy': 1.2}, {'x': -6.617, 'y': 3.256, 'dx': 0.55, 'dy': 1.2}, {'x': -7.567, 'y': 3.256, 'dx': 0.55, 'dy': 1.2}, {'x': -7.567, 'y': 0.656, 'dx': 0.55, 'dy': 1.2}, {'x': -5.667, 'y': 0.656, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'X1', 'value': '4u20329', 'package': '4UCONN_20329_V2', 'pads': [{'x': -20.18, 'y': 1.3, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': 0.65, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': -0.0, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': -0.65, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': -1.3, 'dx': 1.35, 'dy': 0.4}, {'x': -22.955, 'y': 0.75, 'dx': 2.0, 'dy': 1.0}, {'x': -22.955, 'y': -0.75, 'dx': 2.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'MBR054', 'package': 'SOD-123', 'pads': [{'x': -13.288, 'y': 0.965, 'dx': 1.4, 'dy': 1.4}, {'x': -16.988, 'y': 0.965, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'Q3', 'value': 'DMG2305', 'package': 'SOT23-R', 'pads': [{'x': -15.583, 'y': -0.88, 'dx': 0.635, 'dy': 1.016}, {'x': -14.633, 'y': -2.88, 'dx': 0.635, 'dy': 1.016}, {'x': -16.533, 'y': -2.88, 'dx': 0.635, 'dy': 1.016}]}, {'name': 'D2', 'value': 'RED', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -24.227, 'y': 5.842, 'dx': 1.2, 'dy': 1.2}, {'x': -22.127, 'y': 5.842, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'D4', 'value': 'BLUE', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 19.939, 'y': 5.854, 'dx': 0.8, 'dy': 0.8}, {'x': 19.939, 'y': 7.354, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'MDBT1', 'value': 'MDBT50', 'package': 'MDBT50', 'pads': [{'x': 20.895, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 18.995, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 17.395, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 16.995, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 16.195, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 15.395, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 14.995, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 14.595, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 14.195, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 13.795, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 13.395, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 15.795, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 9.995, 'y': 4.8, 'dx': 0.6, 'dy': 0.4}, {'x': 16.595, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 9.995, 'y': 4.0, 'dx': 0.6, 'dy': 0.4}, {'x': 19.795, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 9.995, 'y': 3.2, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': 2.4, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': 1.6, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': 0.8, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': 0.0, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': -0.8, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': -1.6, 'dx': 0.6, 'dy': 0.4}, {'x': 10.895, 'y': 1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 10.895, 'y': 0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 10.895, 'y': -0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 10.895, 'y': -1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 10.895, 'y': -2.0, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': -4.0, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': -2.4, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': -3.2, 'dx': 0.6, 'dy': 0.4}, {'x': 9.995, 'y': -4.8, 'dx': 0.6, 'dy': 0.4}, {'x': 10.995, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 11.795, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 12.595, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 12.995, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 13.795, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 13.395, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 12.195, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 10.895, 'y': 2.0, 'dx': 0.6, 'dy': 0.4}, {'x': 14.195, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 14.595, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 15.395, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 15.795, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 16.195, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 16.595, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 16.995, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 17.395, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 17.795, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 18.595, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 18.995, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 19.395, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 19.795, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 20.195, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 20.895, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 16.595, 'y': 2.0, 'dx': 0.6, 'dy': 0.4}, {'x': 16.595, 'y': 1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 16.595, 'y': 0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 16.595, 'y': -0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 16.595, 'y': -1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 16.595, 'y': -2.0, 'dx': 0.6, 'dy': 0.4}]}, {'name': 'IC2', 'value': 'GD25Q16', 'package': 'USON8', 'pads': [{'x': 16.567, 'y': -7.227, 'dx': 0.5, 'dy': 0.275}, {'x': 16.567, 'y': -6.727, 'dx': 0.5, 'dy': 0.275}, {'x': 16.567, 'y': -6.227, 'dx': 0.5, 'dy': 0.275}, {'x': 16.567, 'y': -5.727, 'dx': 0.5, 'dy': 0.275}, {'x': 14.167, 'y': -7.227, 'dx': 0.5, 'dy': 0.275}, {'x': 14.167, 'y': -6.727, 'dx': 0.5, 'dy': 0.275}, {'x': 14.167, 'y': -6.227, 'dx': 0.5, 'dy': 0.275}, {'x': 14.167, 'y': -5.727, 'dx': 0.5, 'dy': 0.275}]}, {'name': 'LED1', 'value': 'WS2812B3535', 'package': 'LED3535', 'pads': [{'x': -4.263, 'y': -6.16, 'dx': 1.0, 'dy': 0.85}, {'x': -7.763, 'y': -6.16, 'dx': 1.0, 'dy': 0.85}, {'x': -4.263, 'y': -4.41, 'dx': 1.0, 'dy': 0.85}, {'x': -7.763, 'y': -4.41, 'dx': 1.0, 'dy': 0.85}]}, {'name': 'SW2', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': 6.584, 'y': -4.775, 'dx': 0.9, 'dy': 0.9}, {'x': 6.584, 'y': -6.375, 'dx': 0.9, 'dy': 0.9}, {'x': 2.484, 'y': -6.375, 'dx': 0.9, 'dy': 0.9}, {'x': 2.484, 'y': -4.775, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -7.175, 'y': -2.642, 'dx': 1.075, 'dy': 1.0}, {'x': -5.475, 'y': -2.642, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C4', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 5.056, 'y': -1.232, 'dx': 1.075, 'dy': 1.0}, {'x': 6.755, 'y': -1.232, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.554, 'y': -1.054, 'dx': 1.24, 'dy': 1.5}, {'x': -5.654, 'y': -1.054, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C6', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -3.368, 'y': 6.477, 'dx': 1.24, 'dy': 1.5}, {'x': -5.268, 'y': 6.477, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C7', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -13.106, 'y': -2.525, 'dx': 1.5, 'dy': 1.24}, {'x': -13.106, 'y': -0.625, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C8', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 4.955, 'y': -2.718, 'dx': 1.24, 'dy': 1.5}, {'x': 6.856, 'y': -2.718, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C9', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -9.134, 'y': 0.825, 'dx': 1.24, 'dy': 1.5}, {'x': -11.034, 'y': 0.826, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R3', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': -18.644, 'y': -4.901, 'dx': 1.0, 'dy': 1.075}, {'x': -18.644, 'y': -3.201, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '4.7K', 'package': '0603-NO', 'pads': [{'x': -10.934, 'y': -6.121, 'dx': 1.075, 'dy': 1.0}, {'x': -9.234, 'y': -6.121, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R10', 'value': '22', 'package': '0603-NO', 'pads': [{'x': 9.627, 'y': -6.032, 'dx': 1.075, 'dy': 1.0}, {'x': 11.327, 'y': -6.032, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R11', 'value': '22', 'package': '0603-NO', 'pads': [{'x': 10.58, 'y': -7.302, 'dx': 1.075, 'dy': 1.0}, {'x': 12.28, 'y': -7.302, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'L1', 'value': 'DNP', 'package': '_0805MP', 'pads': [{'x': 8.42, 'y': -1.041, 'dx': 1.3, 'dy': 1.2}, {'x': 8.42, 'y': -3.073, 'dx': 1.3, 'dy': 1.2}]}, {'name': 'R12', 'value': '100K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -6.726, 'y': 5.221, 'dx': 0.45, 'dy': 0.9}, {'x': -6.726, 'y': 6.921, 'dx': 0.45, 'dy': 0.9}, {'x': -7.626, 'y': 5.221, 'dx': 0.45, 'dy': 0.9}, {'x': -8.426, 'y': 5.221, 'dx': 0.45, 'dy': 0.9}, {'x': -9.326, 'y': 5.221, 'dx': 0.45, 'dy': 0.9}, {'x': -9.326, 'y': 6.921, 'dx': 0.45, 'dy': 0.9}, {'x': -7.626, 'y': 6.921, 'dx': 0.45, 'dy': 0.9}, {'x': -8.426, 'y': 6.921, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'C10', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 7.874, 'y': 4.357, 'dx': 1.0, 'dy': 1.075}, {'x': 7.874, 'y': 6.057, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -14.732, 'y': 10.414, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 24.384, 'y': -6.921, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'IC1', 'value': 'LSM6DS33', 'package': 'LGA16_3X3MM', 'pads': [{'x': -3.984, 'y': 1.761, 'dx': 0.25, 'dy': 0.5}, {'x': -3.484, 'y': 1.761, 'dx': 0.25, 'dy': 0.5}, {'x': -2.984, 'y': 1.761, 'dx': 0.25, 'dy': 0.5}, {'x': -2.484, 'y': 1.761, 'dx': 0.25, 'dy': 0.5}, {'x': -1.984, 'y': 1.761, 'dx': 0.25, 'dy': 0.5}, {'x': -1.634, 'y': 2.611, 'dx': 0.5, 'dy': 0.25}, {'x': -1.634, 'y': 3.111, 'dx': 0.5, 'dy': 0.25}, {'x': -1.634, 'y': 3.611, 'dx': 0.5, 'dy': 0.25}, {'x': -1.984, 'y': 4.461, 'dx': 0.25, 'dy': 0.5}, {'x': -2.484, 'y': 4.461, 'dx': 0.25, 'dy': 0.5}, {'x': -2.984, 'y': 4.461, 'dx': 0.25, 'dy': 0.5}, {'x': -3.484, 'y': 4.461, 'dx': 0.25, 'dy': 0.5}, {'x': -3.984, 'y': 4.461, 'dx': 0.25, 'dy': 0.5}, {'x': -4.334, 'y': 3.611, 'dx': 0.5, 'dy': 0.25}, {'x': -4.334, 'y': 3.111, 'dx': 0.5, 'dy': 0.25}, {'x': -4.334, 'y': 2.611, 'dx': 0.5, 'dy': 0.25}]}, {'name': 'IC3', 'value': 'LIS3MDL', 'package': 'LGA12_2X2MM', 'pads': [{'x': 1.195, 'y': 1.219, 'dx': 0.275, 'dy': 0.25}, {'x': 1.195, 'y': 1.719, 'dx': 0.275, 'dy': 0.25}, {'x': 1.195, 'y': 2.219, 'dx': 0.275, 'dy': 0.25}, {'x': 1.195, 'y': 2.719, 'dx': 0.275, 'dy': 0.25}, {'x': 0.695, 'y': 2.719, 'dx': 0.25, 'dy': 0.275}, {'x': 0.195, 'y': 2.719, 'dx': 0.25, 'dy': 0.275}, {'x': -0.305, 'y': 2.719, 'dx': 0.275, 'dy': 0.25}, {'x': -0.305, 'y': 2.219, 'dx': 0.275, 'dy': 0.25}, {'x': -0.305, 'y': 1.719, 'dx': 0.275, 'dy': 0.25}, {'x': -0.305, 'y': 1.219, 'dx': 0.275, 'dy': 0.25}, {'x': 0.195, 'y': 1.219, 'dx': 0.25, 'dy': 0.275}, {'x': 0.695, 'y': 1.219, 'dx': 0.25, 'dy': 0.275}]}, {'name': 'C12', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 0.762, 'y': 6.629, 'dx': 1.0, 'dy': 1.075}, {'x': 0.762, 'y': 4.929, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U1', 'value': 'APDS-9960', 'package': 'APDS-9960', 'pads': [{'x': -0.552, 'y': -0.507, 'dx': 0.72, 'dy': 0.6}, {'x': 0.448, 'y': -0.507, 'dx': 0.72, 'dy': 0.6}, {'x': 1.448, 'y': -0.507, 'dx': 0.72, 'dy': 0.6}, {'x': 2.448, 'y': -0.507, 'dx': 0.72, 'dy': 0.6}, {'x': 2.448, 'y': -1.907, 'dx': 0.72, 'dy': 0.6}, {'x': 1.448, 'y': -1.907, 'dx': 0.72, 'dy': 0.6}, {'x': 0.448, 'y': -1.907, 'dx': 0.72, 'dy': 0.6}, {'x': -0.552, 'y': -1.906, 'dx': 0.72, 'dy': 0.6}]}, {'name': 'C13', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 5.056, 'y': 0.063, 'dx': 1.075, 'dy': 1.0}, {'x': 6.755, 'y': 0.063, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'U4', 'value': 'SHT30', 'package': 'SHT3X', 'pads': [{'x': -2.921, 'y': -0.762, 'dx': 1.0, 'dy': 1.7}, {'x': -4.071, 'y': -0.012, 'dx': 0.6, 'dy': 0.25}, {'x': -4.071, 'y': -0.512, 'dx': 0.6, 'dy': 0.25}, {'x': -4.071, 'y': -1.012, 'dx': 0.6, 'dy': 0.25}, {'x': -4.071, 'y': -1.512, 'dx': 0.6, 'dy': 0.25}, {'x': -1.771, 'y': -1.512, 'dx': 0.6, 'dy': 0.25}, {'x': -1.771, 'y': -1.012, 'dx': 0.6, 'dy': 0.25}, {'x': -1.771, 'y': -0.512, 'dx': 0.6, 'dy': 0.25}, {'x': -1.771, 'y': -0.012, 'dx': 0.6, 'dy': 0.25}]}, {'name': 'IC4', 'value': 'MIC_PDM', 'package': 'SPK0415HM4H', 'pads': [{'x': 6.894, 'y': 5.842, 'dx': 0.45, 'dy': 1.2}, {'x': 3.394, 'y': 5.842, 'dx': 0.45, 'dy': 1.2}, {'x': 5.144, 'y': 4.592, 'dx': 2.2, 'dy': 0.45}, {'x': 5.144, 'y': 7.092, 'dx': 2.2, 'dy': 0.45}, {'x': 4.519, 'y': 5.417, 'dx': 0.95, 'dy': 0.45}, {'x': 4.519, 'y': 6.267, 'dx': 0.95, 'dy': 0.45}, {'x': 5.769, 'y': 6.267, 'dx': 0.95, 'dy': 0.45}, {'x': 5.769, 'y': 5.417, 'dx': 0.95, 'dy': 0.45}]}, {'name': 'U5', 'value': 'BMP280', 'package': 'BMP280', 'pads': [{'x': -2.959, 'y': -5.42, 'dx': 0.5, 'dy': 0.35}, {'x': -2.959, 'y': -4.77, 'dx': 0.5, 'dy': 0.35}, {'x': -2.959, 'y': -4.12, 'dx': 0.5, 'dy': 0.35}, {'x': -2.959, 'y': -3.47, 'dx': 0.5, 'dy': 0.35}, {'x': -1.359, 'y': -3.47, 'dx': 0.5, 'dy': 0.35}, {'x': -1.359, 'y': -4.12, 'dx': 0.5, 'dy': 0.35}, {'x': -1.359, 'y': -4.77, 'dx': 0.5, 'dy': 0.35}, {'x': -1.359, 'y': -5.42, 'dx': 0.5, 'dy': 0.35}]}, {'name': 'R7', 'value': '4.7K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 18.509, 'y': 5.944, 'dx': 0.45, 'dy': 0.9}, {'x': 18.509, 'y': 7.644, 'dx': 0.45, 'dy': 0.9}, {'x': 17.608, 'y': 5.944, 'dx': 0.45, 'dy': 0.9}, {'x': 16.809, 'y': 5.944, 'dx': 0.45, 'dy': 0.9}, {'x': 15.909, 'y': 5.944, 'dx': 0.45, 'dy': 0.9}, {'x': 15.909, 'y': 7.644, 'dx': 0.45, 'dy': 0.9}, {'x': 17.608, 'y': 7.644, 'dx': 0.45, 'dy': 0.9}, {'x': 16.809, 'y': 7.644, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -0.572, 'y': 6.629, 'dx': 1.0, 'dy': 1.075}, {'x': -0.572, 'y': 4.929, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R1', 'value': '2.2K', 'package': '0603-NO', 'pads': [{'x': -19.685, 'y': 9.105, 'dx': 1.0, 'dy': 1.075}, {'x': -19.685, 'y': 7.405, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'X2', 'value': 'CON_JST_PH_2PIN_MTPH2', 'package': 'JSTPH2', 'pads': [{'x': -15.605, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -13.605, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -18.005, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}, {'x': -11.205, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}]}], 'big': [{'name': 'X1', 'kind': 'usb', 'package': '4UCONN_20329_V2', 'value': '4u20329', 'x': -22.855, 'y': -0.187, 'w': 6.0, 'h': 8.325, 'd': 2.6, 'bottom': False}, {'name': 'MDBT1', 'kind': 'rfmod', 'package': 'MDBT50', 'value': 'MDBT50', 'x': 17.145, 'y': 0.0, 'w': 15.5, 'h': 10.5, 'd': 2.2, 'bottom': False}, {'name': 'IC4', 'kind': 'mic', 'package': 'SPK0415HM4H', 'value': 'MIC_PDM', 'x': 5.144, 'y': 5.842, 'w': 4.0, 'h': 3.0, 'd': 1.0, 'bottom': False}, {'name': 'X2', 'kind': 'jstph', 'package': 'JSTPH2', 'value': 'CON_JST_PH_2PIN_MTPH2', 'x': -14.605, 'y': 7.124, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}], 'main': None}
T = 1.6
eagle_rows(g, colour=(0.02, 0.02, 0.025), anchored=['3V', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'AREF', 'D10', 'D11', 'D12', 'D13', 'D2', 'D5', 'D6', 'D9', 'EN', 'GND', 'MISO', 'MOSI', 'RST', 'RX', 'SCK', 'SCL', 'SDA', 'TX', 'VBAT', 'VBUS'])
P = kit.palette()
UX, UY = -21.455, 0.0
mod = next(b for b in g["big"] if b["kind"] == "rfmod")      # the MDBT50 module (nRF52840) from the Eagle package outline
CX, CY = mod["x"], mod["y"]
fam.chip_text("nRF52840", 0.9, CX, CY, T + mod["d"] + 0.02)
kit.part_anchor("chip", CX, CY, T + mod["d"] + 0.5)
kit.part_anchor("usb", UX, UY, T + 1.8)
kit.export()
