"""ESP32-S2-DevKitM-1. Units: mm, Z up.
Board 25.40 x 54.00 mm, 21 header pins on each side at 2.54 mm pitch, the two rows 22.86 mm apart: exact, from the
ESP32-S2-DevKitM-1 dimension drawing (dl.espressif.com, V1 Dimensions PDF). Pin order: top view, 3V3 at the top of the
left row (J1) and GND at its bottom, GND at the top of the right row (J3) and RST second. Approximate: the module body,
the USB connector, the two buttons, placed from the same drawing."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 54.00
fam.board(W, H, BT, (0.012, 0.012, 0.016), [])
XL, XR = -22.86 / 2, 22.86 / 2
YTOP = 25.40
for side, x0, rows in (("J1", XL, 21), ("J3", XR, 21)):
    for i in range(rows):
        y = YTOP - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x0, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x0, y, BT + 0.6)

# ---- helpers (drawing-based placement; heights are typical values, not from the drawings)
modp = kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5)


def rf_module(cx, top, W, L, ant, th, label, name="module"):
    """Module with its PCB antenna end at y = top (past the board edge). PCB 0.8 mm, shield over L - ant."""
    cy = top - L / 2
    kit.box("module_pcb", W, L, 0.8, cx, cy, BT, modp)
    sl = L - ant
    scy = top - ant - sl / 2
    kit.box("rf_shield", W - 0.4, sl, th - 0.8, cx, scy, BT + 0.8, P["steel"], 0.2)
    fam.chip_text(label, 1.1, cx, scy, BT + th + 0.01, 1.5708)
    ay = top - ant / 2
    n = 5
    pts = [(cx - (W - 4) / 2, ay - 0.9)]
    for k in range(n):
        x0 = cx - (W - 4) / 2 + k * (W - 4) / n
        pts += [(x0, ay + 0.9), (x0 + (W - 4) / n / 2, ay + 0.9), (x0 + (W - 4) / n / 2, ay - 0.9), (x0 + (W - 4) / n, ay - 0.9)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if abs(x1 - x0) > 0.01:
            kit.box("antenna", abs(x1 - x0) + 0.35, 0.35, 0.03, (x0 + x1) / 2, y0, BT + 0.8, P["gold"])
        else:
            kit.box("antenna", 0.35, abs(y1 - y0) + 0.35, 0.03, x0, (y0 + y1) / 2, BT + 0.8, P["gold"])
    kit.part_anchor(name, cx, scy, BT + th + 0.8)


def tact(name, x, y, w=4.0, d=4.6, h=1.6):
    kit.box(name, w, d, h, x, y, BT, P["steel"], 0.15)
    kit.cyl(name + "_cap", 1.0, 0.5, x, y, BT + h, P["ic"], 20)
    kit.part_anchor(name.replace("_btn", ""), x, y, BT + h + 1.0)


def usb_micro(x, front, name="usb"):
    kit.box("usb_micro", 8.0, 5.7, 2.8, x, front + 2.85, BT, P["steel"], 0.2)
    kit.box("usb_micro_mouth", 6.0, 0.3, 1.5, x, front + 0.1, BT + 0.6, P["ic"])
    kit.part_anchor(name, x, front + 2.85, BT + 3.6)


def usb_c(x, front, name):
    kit.box("usb_c_" + name, 9.0, 7.3, 3.2, x, front + 3.65, BT, P["steel"], 0.5)
    kit.box("usb_c_mouth", 7.0, 0.3, 1.6, x, front + 0.1, BT + 0.8, P["ic"])
    kit.part_anchor(name, x, front + 3.65, BT + 4.0)


def sot223(x, y):
    kit.box("ldo", 3.5, 6.5, 1.6, x, y, BT, P["ic"], 0.1)
    kit.box("ldo_tab", 3.0, 3.0, 0.3, x + 3.0, y, BT, P["tin"])


def qfn5(x, y, name="uart_bridge"):
    kit.box(name, 5.0, 5.0, 0.9, x, y, BT, P["ic"], 0.05)
    for k in range(7):
        for s in (-1, 1):
            o = -1.8 + k * 0.6
            kit.box("qfn_pad", 0.3, 0.6, 0.05, x + o, y + s * 2.7, BT, P["tin"])
            kit.box("qfn_pad", 0.6, 0.3, 0.05, x + s * 2.7, y + o, BT, P["tin"])


def rgb(x, y, name="rgb"):
    kit.box("rgb_led", 2.0, 2.0, 0.8, x, y, BT, P["white"], 0.1)
    kit.part_anchor(name, x, y, BT + 1.6)


rf_module(0, H / 2 + 4.8, 15.4, 20.5, 5.1, 2.4, "ESP32-S2-MINI-1")
sot223(-0.2, 6.8)
qfn5(0.2, -10.0)
kit.box("rgb_led", 2.0, 2.0, 0.8, -5.6, -1.9, BT, P["white"], 0.1)
usb_micro(0.2, -H / 2 - 0.3)
tact("boot_btn", -7.1, -23.8); tact("reset_btn", 6.7, -23.8)
kit.text("S2 DEVKITM-1", 1.4, 0, -4.0, BT + 0.02, P["silk"])

kit.export()
