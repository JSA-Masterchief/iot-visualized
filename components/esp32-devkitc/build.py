"""ESP32-DevKitC V4, from Espressif's dimension drawing (see component.json sources). Units: mm."""
import math
import kit

kit.start()
P = kit.palette()
modp = kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5)

BW, BH, BT = 27.94, 48.26, 1.6           # board outline and thickness
ROWS = 25.40                              # distance between the two header rows
FIRST = BH / 2 - 1.25                     # top pin centre

board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb"])
J2 = ["3V3", "EN", "VP", "VN", "IO34", "IO35", "IO32", "IO33", "IO25", "IO26", "IO27", "IO14", "IO12", "GND", "IO13", "SD2", "SD3", "CMD", "5V"]
J3 = ["GND", "IO23", "IO22", "TX", "RX", "IO21", "GND", "IO19", "IO18", "IO5", "IO17", "IO16", "IO4", "IO0", "IO2", "IO15", "SD1", "SD0", "CLK"]
for side, names, x in (("J2", J2, -ROWS / 2), ("J3", J3, ROWS / 2)):
    out = -1 if x < 0 else 1
    for i, n in enumerate(names):
        y = FIRST - i * kit.PITCH
        kit.drill(board, 0.5, x, y)
        for zz in (BT, -0.035):
            kit.cyl("pad", 0.85, 0.035, x, y, zz, P["gold"], 24)
        kit.male_pin(f"{side}_{i+1}", x, y, BT, P["gold"], P["plastic"])
        kit.pin_anchor(f"{side}_{i+1}", x + out * 3.4, y, BT + 1.0)
        kit.text(n.replace("IO", ""), 0.8, x - out * 1.75, y, BT + 0.02, P["silk"], -out * math.pi / 2)

# ESP32-WROOM-32 module: 18 x 25.5 mm, its antenna end 6.04 mm past the board's top edge
MTOP = BH / 2 + 6.04; ML = 25.5; MY = MTOP - ML / 2
kit.box("module_pcb", 18.0, ML, 0.8, 0, MY, BT, modp)
for i in range(19):
    yy = MTOP - 7.0 - i * 1.27 * 0.95
    if yy < MTOP - ML + 0.8:
        break
    for sx in (-9.0, 9.0):
        kit.box("module_pad", 1.0, 0.9, 0.05, sx, yy, BT + 0.8, P["gold"])
shield_h = ML - 6.8
kit.box("rf_shield", 17.0, shield_h, 2.3, 0, MTOP - 6.8 - shield_h / 2, BT + 0.8, P["steel"], 0.25)
kit.text("ESP32-WROOM-32", 1.35, 0, MTOP - 6.8 - shield_h * 0.42, BT + 3.1, P["ic"])
kit.text("Wi-Fi + BT", 1.0, 0, MTOP - 6.8 - shield_h * 0.58, BT + 3.1, P["ic"])
ay = MTOP - 2.2
pts = [(-7.5, ay)]
for k in range(6):
    x0 = -7.5 + k * 2.6
    pts += [(x0, ay + 1.6), (x0 + 1.3, ay + 1.6), (x0 + 1.3, ay), (x0 + 2.6, ay)]
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    if abs(x1 - x0) > 0.01:
        kit.box("antenna", abs(x1 - x0) + 0.35, 0.35, 0.03, (x0 + x1) / 2, y0, BT + 0.8, P["gold"])
    else:
        kit.box("antenna", 0.35, abs(y1 - y0) + 0.35, 0.03, x0, (y0 + y1) / 2, BT + 0.8, P["gold"])
kit.part_anchor("module", 0, MY - 2, BT + 3.2)
kit.part_anchor("antenna", 0, MTOP - 2.5, BT + 1.0)

# Lower half. Positions below are approximate (placed from photos), only the outline,
# headers and module position come from the drawing.
Y0 = BH / 2
def at(d): return Y0 - d
kit.box("ams1117_body", 6.5, 3.5, 1.6, -1.2, at(28.0), BT, P["ic"], 0.1)
kit.box("ams1117_tab", 3.0, 1.2, 0.25, -1.2, at(25.6), BT, P["tin"])
for dx in (-2.3, 0, 2.3):
    kit.box("ams1117_leg", 0.7, 1.4, 0.25, -1.2 + dx, at(30.4), BT, P["tin"])
kit.part_anchor("regulator", -1.2, at(28.0), BT + 1.7)
kit.box("cp2102n", 5.0, 5.0, 0.9, 0.2, at(35.0), BT, P["ic"], 0.05)
kit.cyl("cp2102n_dot", 0.35, 0.02, -1.6, at(33.2), BT + 0.9, P["silk"], 12)
for k in range(7):
    for s in (-1, 1):
        kit.box("qfn_pad", 0.3, 0.6, 0.05, 0.2 - 1.8 + k * 0.6, at(35.0) + s * 2.7, BT, P["tin"])
        kit.box("qfn_pad", 0.6, 0.3, 0.05, 0.2 + s * 2.7, at(35.0) - 1.8 + k * 0.6, BT, P["tin"])
kit.part_anchor("usbuart", 0.2, at(35.0), BT + 1.0)
for x, nm in ((-6.4, "EN"), (6.4, "Boot")):
    kit.box(f"btn_{nm}", 3.0, 5.4, 1.6, x, at(43.6), BT, P["tin"], 0.1)
    kit.box(f"btn_{nm}_cap", 1.4, 2.6, 0.7, x, at(43.6), BT + 1.6, P["plastic"], 0.2)
    kit.text(nm, 1.0, x, at(39.6), BT + 0.02, P["silk"])
    kit.part_anchor("button" + nm, x, at(43.6), BT + 2.4)
kit.box("micro_usb", 7.5, 5.6, 2.5, 0, -BH / 2 + 2.2, BT, P["steel"], 0.15)
kit.box("micro_usb_mouth", 6.0, 0.3, 1.6, 0, -BH / 2 - 0.55, BT + 0.45, P["ic"])
kit.part_anchor("usb", 0, -BH / 2 + 2.2, BT + 2.6)
kit.box("led_power", 1.6, 0.8, 0.6, -4.9, at(38.8), BT, P["red"], 0.05)
kit.part_anchor("led", -4.9, at(38.8), BT + 0.7)
for (x, y, r) in ((-4.6, 25.8, 0), (-4.6, 27.8, 0), (-3.8, 31.2, 1), (-4.7, 33.5, 1), (-4.0, 35.6, 1),
                  (5.6, 33.0, 0), (5.6, 37.0, 0), (-2.2, 40.0, 1), (0, 40.0, 1), (2.2, 40.0, 1)):
    w, h = (1.6, 0.8) if r == 0 else (0.8, 1.6)
    kit.box("passive", w, h, 0.5, x, at(y), BT, P["ceramic"] if (int(x * 10) % 2) else P["ic"], 0.04)
for (x, y) in ((6.2, 28.0), (6.2, 32.4)):
    kit.box("sot23", 2.9, 1.3, 1.0, x, at(y), BT, P["ic"], 0.05)

kit.export()
