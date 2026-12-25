"""W1 board review (model accuracy), applied by common.emit() right after a generator wrote a board's files.

Every fix lives here so that regenerating a batch reproduces it: the Nucleo-64/32 layouts (UM1724 / UM1956 figures),
the Espressif dev kit placement (dimension drawings), the Adafruit module shield + antenna zone, tact buttons and
NeoPixels, the PCB colours sampled from product photos, and the corrected texts / sources. Each function checks that
the generator output still has the shape it expects and skips quietly when a fix is already applied.
"""
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent.parent / "components"


def _notes(cid, text, absolute=False):
    cj = R / cid / "component.json"
    d = json.loads(cj.read_text(encoding="utf-8"))
    d["model_notes"] = text if absolute else d["model_notes"].rstrip() + " [W1 review] " + text
    cj.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


# ------------------------------------------------------------------ Nucleo-64
IDS = {"nucleo-f103rb": "STM32F103RB", "nucleo-f401re": "STM32F401RE", "nucleo-f410rb": "STM32F410RB",
       "nucleo-f411re": "STM32F411RE", "nucleo-f446re": "STM32F446RE", "nucleo-l053r8": "STM32L053R8",
       "nucleo-l452re": "STM32L452RE", "nucleo-l476rg": "STM32L476RG"}

TEMPLATE = '''"""STM32 Nucleo-64 {chip} (MB1136 layout). Units: mm, Z up.
Outline (70 x 82.5 mm) and the Arduino header pin positions come from UM1724 Figure 5 / Table 16. Everything else
(white PCB, ST-MORPHO headers, ST-LINK part, buttons, chips, jumpers) is placed by measuring UM1724 Figure 1, the
top-view render of the board, at about 14 px/mm: good to about 1 mm, body heights are typical, not from a drawing.
Mounting holes and small passives are not modelled."""
import kit, fam

kit.start()
P = kit.palette()
BT = 1.6
PCB = kit.mat("pcb_nucleo_white", (0.72, 0.73, 0.75), 0, .5)
BLUE = kit.mat("nucleo_blue", (0.02, 0.10, 0.75), 0, .4)
YEL = kit.mat("tantalum", (0.8, 0.5, 0.05), 0, .5)
kit.box("pcb", 70.0, 82.5, BT, 0, 0, 0, PCB, 0.0)


def X(px): return -24.13 + (px - 143) / 14.0        # pixel in UM1724 Fig 1 -> mm
def Y(py): return -2.89 - (py - 632) / 14.0


def female(name, x, ys):
    yc = (min(ys) + max(ys)) / 2
    kit.box(name, 2.54, max(ys) - min(ys) + 2.54, 8.5, x, yc, BT, P["plastic"], 0.12)
    for y in ys:
        kit.box(name + "_mouth", 1.0, 1.0, 0.05, x, y, BT + 8.5, P["gold"])


def male_block(name, xs, ys, h=2.5):
    kit.box(name, (max(xs) - min(xs)) + 2.54, (max(ys) - min(ys)) + 2.54, h, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, BT, P["plastic"], 0.1)
    for x in xs:
        for y in ys:
            kit.box(name + "_pin", 0.64, 0.64, 11.0, x, y, BT - 3.0, P["gold"], 0.06)


# ---- Arduino headers (pin anchors); pins listed as (id, x, y)
PINS = {pins}
for pid, x, y in PINS:
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(pid, x + (-3.5 if x > 0 else 3.5), y, BT + 9.5)
female("CN6_power", -24.13, [-2.89 + 2.54] + [-2.89 - 2.54 * k for k in range(7)])
female("CN8_analog", -24.13, [-23.85 - 2.54 * k for k in range(6)])
female("CN5_digital", 24.13, [8.95 - 2.54 * k for k in range(10)])
female("CN9_digital", 24.13, [-18.45 - 2.54 * k for k in range(8)])

# ---- ST-MORPHO male headers CN7 (left) and CN10 (right), 2 x 19
ys = [10.04 - 2.54 * k for k in range(19)]
male_block("CN7_morpho", [-30.97, -28.43], ys)
male_block("CN10_morpho", [28.43, 30.97], ys)
# top corner 2-pin headers (CN12 left, CN11 right) and the ST-LINK jumpers / SWD header
male_block("CN12", [X(55)], [Y(55) , Y(55) - 2.54])
male_block("CN11", [X(920)], [Y(100), Y(100) - 2.54])
male_block("CN4_swd", [X(127)], [Y(170) - 2.54 * k for k in range(5)])
male_block("CN2_jumpers", [X(310) - 1.27, X(310) + 1.27], [Y(60), Y(60) - 2.54, Y(140), Y(140) - 2.54])
male_block("JP1", [X(470) - 1.27, X(470) + 1.27], [Y(45)])
male_block("CN3", [X(180) - 1.27, X(180) + 1.27], [Y(310)])

# ---- mini-USB (ST-LINK), buttons, chips
kit.box("usb", 8.4, 9.0, 3.9, X(635), Y(85), BT, P["steel"], 0.2)
kit.box("usb_mouth", 6.2, 0.4, 1.6, X(635), Y(85) + 4.55, BT + 1.1, P["ic"])
kit.part_anchor("usb", X(635), Y(85), BT + 4.7)
for nm, px, cap in (("user_button", 365, BLUE), ("reset_button", 575, P["ic"])):
    kit.box(nm, 6.0, 6.0, 3.5, X(px), Y(420), BT, P["steel"], 0.2)
    kit.cyl(nm + "_cap", 1.7, 1.2, X(px), Y(420), BT + 3.5, cap, 24)
    kit.part_anchor(nm, X(px), Y(420), BT + 5.2)
# main MCU, LQFP64 10 x 10
kit.box("mcu", 10.0, 10.0, 1.4, X(437), Y(780), BT, P["ic"], 0.1)
for k in range(16):
    for s in (-1, 1):
        o = -4.5 + k * 0.6
        kit.box("lqfp_leg", 0.25, 1.4, 0.2, X(437) + o, Y(780) + s * 5.6, BT, P["tin"])
        kit.box("lqfp_leg", 1.4, 0.25, 0.2, X(437) + s * 5.6, Y(780) + o, BT, P["tin"])
fam.chip_text("{chip}", 1.0, X(437), Y(780), BT + 1.41)
kit.part_anchor("mcu", X(437), Y(780), BT + 2.2)
# ST-LINK MCU, LQFP48 7 x 7
kit.box("stlink", 7.0, 7.0, 1.4, X(475), Y(225), BT, P["ic"], 0.1)
for k in range(12):
    for s in (-1, 1):
        o = -3.3 + k * 0.6
        kit.box("lqfp_leg", 0.25, 1.2, 0.2, X(475) + o, Y(225) + s * 4.1, BT, P["tin"])
        kit.box("lqfp_leg", 1.2, 0.25, 0.2, X(475) + s * 4.1, Y(225) + o, BT, P["tin"])
kit.part_anchor("stlink", X(475), Y(225), BT + 2.2)
# crystals, regulator, tantalum caps, diode, LEDs
kit.box("x1_crystal", 4.0, 10.0, 3.0, X(344), Y(250), BT, P["steel"], 0.8)
kit.box("x2_crystal", 7.0, 4.3, 1.6, X(280), Y(1025), BT, P["ic"], 0.1)
kit.box("u3_regulator", 3.5, 6.5, 1.6, X(385), Y(518), BT, P["ic"], 0.1)
kit.box("c16", 3.6, 2.8, 2.0, X(265), Y(532), BT, YEL, 0.2)
kit.box("c17", 2.4, 3.2, 1.8, X(490), Y(512), BT, YEL, 0.2)
kit.box("d4", 5.0, 2.6, 2.0, X(270), Y(495), BT, P["ic"], 0.1)
kit.box("ld3_pwr", 1.6, 0.8, 0.6, X(300), Y(628), BT, P["red"], 0.05)
kit.box("ld2_user", 1.6, 0.8, 0.6, X(600), Y(615), BT, P["green"], 0.05)
kit.part_anchor("user_led", X(600), Y(615), BT + 1.4)
kit.box("ld1_com", 3.0, 3.0, 1.0, X(820), Y(100), BT, P["white"], 0.3)
kit.text("STM32 Nucleo-64", 1.7, X(560), Y(1068), BT + 0.02, P["silk"])
kit.export()
'''

def _nucleo64(cid):
    chip = IDS[cid]
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "ST-MORPHO" in t:
        return
    pins = [(m.group(1), float(m.group(2)), float(m.group(3))) for m in re.finditer(r'kit\.pin_anchor\("([A-Z0-9_]+)", (-?[\d.]+), (-?[\d.]+),', t)]
    assert len(pins) == 31, (cid, len(pins))
    pins = [(i, round(x - (3.5 if x > 0 else -3.5), 2), y) for i, x, y in pins]
    p.write_text(TEMPLATE.replace("{chip}", chip).replace("{pins}", repr(pins)), encoding="utf-8")
    _notes(cid, ("Outline (70 x 82.5 mm) and the Arduino header pin positions come from ST UM1724 (Figure 5, Table 16). The white PCB, "
                 "ST-MORPHO headers CN7/CN10 (2 x 19 male), the Arduino sockets CN5/CN6/CN8/CN9, the ST-LINK part with its mini-USB, SWD header and jumpers, "
                 "the two buttons, both LQFP chips, crystals, regulator and LEDs are placed by measuring UM1724 Figure 1 (top-view render of the MB1136 board) "
                 "at about 14 px/mm, good to about 1 mm; body heights are typical values, not from a drawing. The same MB1136 layout is used for every Nucleo-64 "
                 "in this site, only the MCU label differs. Mounting holes, the ST logo and the small passives are not modelled. The pin anchors sit above the Arduino sockets, "
                 "on their inner side."), absolute=True)


L432_TAIL = '''# placement measured from UM1956 Figure 12 (top-layer drawing): 21.6 px/mm on the 18.54 x 50.29 mm outline
kit.box("mcu", 5.0, 5.0, 1.0, 0.5, -6.1, BT, P["ic"], 0.1)
for k in range(8):
    for s in (-1, 1):
        o = -2.1 + k * 0.6
        kit.box("qfn_pad", 0.3, 0.6, 0.05, 0.5 + o, -6.1 + s * 2.6, BT, P["tin"])
        kit.box("qfn_pad", 0.6, 0.3, 0.05, 0.5 + s * 2.6, -6.1 + o, BT, P["tin"])
fam.chip_text("STM32L432", 0.7, 0.5, -6.1, BT + 1.01)
kit.part_anchor("mcu", 0.5, -6.1, BT + 1.0 + 0.8)
kit.box("stlink_chip", 4.4, 6.5, 1.1, 0.0, 5.2, BT, P["ic"], 0.1)       # U1, ST-LINK (package outline from the drawing)
kit.box("usb", 7.5, 5.5, 2.8, -0.8, 22.3, BT, P["steel"], 0.2)         # CN1 micro-B
kit.box("usb_mouth", 5.5, 0.3, 1.4, -0.8, 25.1, BT + 0.7, P["ic"])
kit.part_anchor("usb", -0.8, 22.3, BT + 2.8 + 0.8)
kit.box("user_button", 6.4, 4.0, 2.5, 0.0, -23.3, BT, P["steel"], 0.2)   # B1 is the RESET button on this board (UM1956)
kit.box("user_button_cap", 3.0, 2.0, 0.8, 0.0, -23.3, BT + 2.5, P["ic"], 0.2)
kit.part_anchor("user_button", 0.0, -23.3, BT + 2.5 + 0.8)
kit.box("ld3_user_led", 1.6, 0.8, 0.6, 5.2, -23.3, BT, P["green"], 0.1)
kit.part_anchor("user_led", 5.2, -23.3, BT + 0.6 + 0.8)
kit.box("ld2_pwr_led", 1.6, 0.8, 0.6, -5.1, -23.3, BT, P["red"], 0.1)
kit.box("ld1_com", 2.5, 2.5, 0.8, -8.0, 20.6, BT, P["white"], 0.2)
kit.export()
'''


def _l432(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "UM1956 Figure 12" in t:
        return
    t = t[: t.index('kit.box("mcu"')] + L432_TAIL
    t = t.replace('kit.mat("pcb_nucleo", (0.03, 0.2, 0.09), 0, .5)', 'kit.mat("pcb_nucleo_white", (0.72, 0.73, 0.75), 0, .5)')
    p.write_text(t, encoding="utf-8")
    cj = R / cid / "component.json"
    d = json.loads(cj.read_text(encoding="utf-8"))
    for pp in d["parts"]:
        if pp["id"] == "user_button":
            pp["name"] = pp["text"] = "Reset button B1 (on this board B1 is the reset button; the board has no user button)"
    d["model_notes"] = ("Outline (18.54 x 50.29 mm) and the two 15-pin rows (2.54 mm pitch, 15.24 mm apart) come from UM1956 Figure 5. White PCB, the micro-USB at the top end, "
                        "the ST-LINK chip, the STM32 (drawn as a 5 x 5 mm QFN, as in the part list), the reset button B1 and the LEDs LD1/LD2/LD3 are placed by measuring UM1956 Figure 12 (top-layer drawing) at about 21.6 px/mm, good to about 0.5 mm; body heights are typical. "
                        "Solder bridges, crystal, regulator and mounting holes are not modelled. Every pin has one anchor, on the outside of its row.")
    cj.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


# ------------------------------------------------------------------ Espressif dev kits
HELPERS = '''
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

'''

BOARDS = {
 "esp32-c3-devkitm-1": dict(label="ESP32-C3-MINI-1", tail='''
rf_module(0, H / 2 + 5.4, 13.2, 16.6, 4.1, 2.4, "ESP32-C3-MINI-1")
sot223(-2.2, 0.9); part_ldo = kit.part_anchor("ldo", -2.2, 0.9, BT + 2.4)
qfn5(-3.3, -6.7)
rgb(6.5, 2.7)
usb_micro(0, -H / 2 - 0.9)
tact("boot_btn", -8.0, -16.6); tact("reset_btn", 7.3, -16.6)
'''),
 "esp32-c3-devkitc-02": dict(tail='''
rf_module(0, H / 2 + 5.75, 18.0, 20.0, 5.7, 3.2, "ESP32-C3-WROOM-02")
sot223(-2.2, 0.9)
qfn5(-2.5, -6.4)
kit.box("rgb_led", 2.0, 2.0, 0.8, 6.5, 3.1, BT, P["white"], 0.1)
usb_micro(0, -H / 2 - 0.9)
tact("boot_btn", -8.0, -16.6); tact("reset_btn", 7.5, -16.6)
'''),
 "esp32-c6-devkitc-1": dict(tail='''
rf_module(0, H / 2 + 6.35, 18.0, 25.5, 6.3, 3.1, "ESP32-C6-WROOM-1")
sot223(2.1, 2.7); kit.part_anchor("ldo", 2.1, 2.7, BT + 2.4)
qfn5(2.1, -6.9)
rgb(-7.0, -6.9)
usb_c(-6.9, -H / 2 - 0.4, "uart"); usb_c(6.8, -H / 2 - 0.4, "usb")
tact("boot_btn", 4.4, -12.9); tact("reset_btn", -5.5, -12.9)
'''),
 "esp32-devkitm-1": dict(tail='''
rf_module(0, H / 2 + 5.4, 13.2, 16.6, 4.1, 2.4, "ESP32-MINI-1")
usb_micro(0, -H / 2 - 0.7)
tact("boot_btn", -7.1, -18.1); tact("reset_btn", 7.1, -18.1)
kit.text("ESP32 DEVKITM-1", 1.2, 0, -2.0, BT + 0.02, P["silk"])
'''),
 "esp32-h2-devkitm-1": dict(tail='''
rf_module(0, H / 2 + 5.4, 13.2, 16.6, 4.1, 2.4, "ESP32-H2-MINI-1")
sot223(2.8, 6.2); kit.part_anchor("ldo", 2.8, 6.2, BT + 2.4)
qfn5(2.2, -3.6)
rgb(-6.5, -3.6)
usb_c(-7.6, -H / 2 - 0.5, "uart"); usb_c(7.1, -H / 2 - 0.5, "usb")
tact("boot_btn", 5.6, -10.3); tact("reset_btn", -4.6, -10.3)
'''),
 "esp32-s2-devkitm-1": dict(tail='''
rf_module(0, H / 2 + 4.8, 15.4, 20.5, 5.1, 2.4, "ESP32-S2-MINI-1")
sot223(-0.2, 6.8)
qfn5(0.2, -10.0)
kit.box("rgb_led", 2.0, 2.0, 0.8, -5.6, -1.9, BT, P["white"], 0.1)
usb_micro(0.2, -H / 2 - 0.3)
tact("boot_btn", -7.1, -23.8); tact("reset_btn", 6.7, -23.8)
kit.text("S2 DEVKITM-1", 1.4, 0, -4.0, BT + 0.02, P["silk"])
'''),
 "esp32-s3-devkitc-1": dict(tail='''
rf_module(0, H / 2 + 6.35, 18.0, 25.5, 6.3, 3.1, "ESP32-S3-WROOM-1")
sot223(-0.4, 6.3); kit.part_anchor("ldo", -0.4, 6.3, BT + 2.4)
qfn5(-0.6, -10.9)
rgb(-5.4, -3.4)
usb_c(-7.1, -H / 2 - 0.45, "uart"); usb_c(6.3, -H / 2 - 0.45, "usb")
tact("boot_btn", -5.2, -17.4); tact("reset_btn", 4.8, -17.4)
'''),
 "esp32-pico-kit-1": dict(tail=None),
}

NOTE_ESP = ("PCB colour (black), module size and the position of the module, USB connector(s), buttons, LDO, USB-UART bridge and RGB LED were redone from the "
            "Espressif drawing named in the sources, measured off the drawing at its own scale (about 0.5 mm). The module's antenna end overhangs the PCB edge, as in the drawing "
            "(the antenna keep-out lies beyond the board outline). Module dimensions (PCB 0.8 mm, shield length = module length minus antenna) are from the module datasheet "
            "physical-dimension figure; the shield is drawn about 0.4 mm narrower than the module and its height is the module thickness. The antenna trace is a schematic meander, "
            "not the real trace. Connector, button, LDO and bridge body heights are typical values, not from the drawing; the remaining small passives are not modelled.")


def _espdk(cid):
    spec = BOARDS[cid]
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "def rf_module" in t or (spec["tail"] is None and "(0.02, 0.3, 0.1)" not in t and 'P["pcb_teal"]' not in t):
        return
    t = t.replace('(0.02, 0.3, 0.1)', '(0.012, 0.012, 0.016)').replace('P["pcb_teal"]', 'P["pcb"]')
    if spec["tail"] is not None:
        i = t.index('kit.box("module"')
        head = t[:i]
        if "import kit, fam" not in head:
            head = head.replace("import kit\n", "import kit, fam\n")
        t = head + HELPERS + spec["tail"] + "\nkit.export()\n"
    p.write_text(t, encoding="utf-8")
    note = NOTE_ESP if spec["tail"] is not None else "PCB colour changed to black (the Espressif photo and drawing show a black board). Everything else unchanged and still approximate: the 7 x 7 mm ESP32-PICO-V3 chip, the USB-UART bridge, buttons and connector are placed by eye; the PCB antenna trace at the far end of the board is not modelled; the 17.9 mm row spacing is read off the pin image."
    _notes(cid, note)


# ------------------------------------------------------------------ Adafruit Eagle boards
OLD_RF = '''        elif k == "rfmod":
            kit.box("module", w, h, d, x, y, z0, steel, 0.2)
            if b["name"] == g.get("main") and b.get("value"):
                fam.chip_text(b["value"][:10], min(w, h) * 0.12 + 0.3, x, y, face + 0.02)
'''
NEW_RF = '''        elif k == "rfmod":
            mi = g.get("modinfo") if b["name"] == g.get("main") else None
            if mi:
                # module PCB 0.8 mm, shield over (length - antenna), schematic gold antenna meander in the antenna zone
                horiz = w >= h
                L, Wd, c = (w, h, x) if horiz else (h, w, y)
                sgn = 1 if c > 0 else -1
                kit.box("module_pcb", w, h, 0.8, x, y, z0, kit.mat("big_modpcb", (0.02, 0.03, 0.05), 0, .5), 0.05)
                sl = L - mi["ant"]
                sc = c - sgn * mi["ant"] / 2
                sx, sy = (sc, y) if horiz else (x, sc)
                kit.box("module", sl if horiz else Wd - 0.4, Wd - 0.4 if horiz else sl, d - 0.8, sx, sy, z0 + 0.8, steel, 0.2)
                fam.chip_text(mi["label"], 1.0, sx, sy, face + 0.02, 0 if horiz else 1.5708)
                u0 = c + sgn * (L / 2 - mi["ant"]) + sgn * 0.8
                step = (mi["ant"] - 1.6) / 5
                vv = Wd / 2 - 1.5
                pts = []
                for kk in range(6):
                    u = u0 + sgn * kk * step
                    a, bb = (-vv, vv) if kk % 2 == 0 else (vv, -vv)
                    pts += [(a, u), (bb, u)]
                for (v0, u0_), (v1, u1_) in zip(pts, pts[1:]):
                    p0 = (u0_, y + v0) if horiz else (x + v0, u0_)
                    p1 = (u1_, y + v1) if horiz else (x + v1, u1_)
                    kit.box("antenna", abs(p1[0] - p0[0]) + 0.3, abs(p1[1] - p0[1]) + 0.3, 0.03, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z0 + 0.8, kit.mat("big_gold", (0.9, 0.68, 0.32), 1, .3))
            else:
                kit.box("module", w, h, d, x, y, z0, steel, 0.2)
                if b["name"] == g.get("main") and b.get("value"):
                    fam.chip_text(b["value"][:10], min(w, h) * 0.12 + 0.3, x, y, face + 0.02)
'''

OLD_SMD = '''        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)'''
NEW_SMD = '''        nm_ = e["name"].upper()
        if nm_.startswith("SW") and len(pads) >= 4 and "BTN" in pk:
            mm_ = re.search(r"(\\d+\\.?\\d*)X(\\d+\\.?\\d*)", pk)
            bx_, by_ = (float(mm_.group(1)), float(mm_.group(2))) if mm_ else (x1 - x0 + 0.8, y1 - y0 + 0.8)
            if (x1 - x0 >= y1 - y0) != (bx_ >= by_):
                bx_, by_ = by_, bx_
            kit.box("tact", bx_, by_, 1.8, mx, my, t, kit.mat("tact_steel", (0.72, 0.73, 0.75), 1, .38), 0.15)
            kit.cyl("tact_cap", min(bx_, by_) * 0.32, 0.5, mx, my, t + 1.8, p["ic"], 16)
            continue
        if ("LED" in pk and ("3535" in pk or "1515" in pk)) or "SK6805" in pk or "WS2812" in (e.get("value") or "").upper():
            sz_ = 3.5 if "3535" in pk else 1.5
            kit.box("neopixel", sz_, sz_, 1.0 if sz_ > 2 else 0.8, mx, my, t, kit.mat("neo_white", (0.9, 0.9, 0.85), 0, .4), 0.1)
            kit.cyl("neopixel_lens", sz_ * 0.32, 0.05, mx, my, t + (1.0 if sz_ > 2 else 0.8), kit.mat("neo_lens", (0.95, 0.85, 0.55), 0, .3), 20)
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)'''

MODINFO = {
 "adafruit-feather-esp32-c6": dict(label="ESP32-C6-MINI-1", ant=4.1, src="ESP32-C6-MINI-1 datasheet v1.5, Figure 10-1/10-2: module 16.6 x 13.2 mm, the antenna-less MINI-1U body is 12.5 mm long, so the antenna zone is 4.1 mm"),
 "adafruit-feather-esp32-s2": dict(label="ESP32-S2-MINI-2", ant=5.1, src="ESP32-S2-MINI-2 datasheet v1.4 Figure 9-1: module 20.5 x 15.4 mm; MINI-2U is 15.4 mm long, so the antenna zone is 5.1 mm (the Eagle footprint here is 20.24 x 15.65 mm)"),
 "adafruit-feather-esp32-s3": dict(label="ESP32-S3-MINI-1", ant=5.1, src="ESP32-S3-MINI-1 datasheet Figures 10-1/10-2: module 20.5 x 15.4 mm, MINI-1U 15.4 mm long, so the antenna zone is 5.1 mm (the Eagle footprint here is 20.24 x 15.65 mm)"),
 "adafruit-feather-esp32-v2": dict(label="ESP32-PICO-MINI-02", ant=4.1, src="module footprint 16.6 x 13.2 mm from the Eagle file; the 4.1 mm antenna zone is assumed equal to the other 16.6 x 13.2 mm MINI modules (the PICO-MINI-02 datasheet could not be read)"),
}

ADA_IDS = ["adafruit-feather-esp32-c6", "adafruit-feather-esp32-s2", "adafruit-feather-esp32-s3", "adafruit-feather-esp32-v2",
           "adafruit-feather-m4-express", "adafruit-feather-rp2040", "adafruit-feather-rp2350", "adafruit-itsybitsy-m4",
           "adafruit-qt-py-esp32-s3", "adafruit-qt-py-rp2040"]


def _ada(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "mi = g.get(\"modinfo\")" in t:
        return
    assert OLD_RF in t and OLD_SMD in t, cid
    t = t.replace(OLD_RF, NEW_RF).replace(OLD_SMD, NEW_SMD)
    if "import re" not in t:
        t = t.replace("import math\n", "import math\nimport re\n", 1)
    if cid in MODINFO:
        mi = MODINFO[cid]
        t = t.replace("\neagle_multi(g,", f"\ng[\"modinfo\"] = dict(label={mi['label']!r}, ant={mi['ant']})\neagle_multi(g,", 1)
    p.write_text(t, encoding="utf-8")
    s = "Tactile buttons are drawn as silver bodies with a black cap (body size from the Eagle package name, height about 1.8 mm, approximate) and NeoPixel/RGB LEDs as white bodies with a lens (size from the package name, height approximate)."
    if cid in MODINFO:
        s += f" The wireless module is drawn as a 0.8 mm PCB with a shield over all but the antenna end, plus a schematic gold meander (not the real trace): {MODINFO[cid]['src']}."
    _notes(cid, s)


# ------------------------------------------------------------------ colours and corrected texts
def _sub(cid, old, new):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if old not in t:
        return False
    p.write_text(t.replace(old, new), encoding="utf-8")
    return True


COLOURS = {
    "arduino-mega-2560": ('P["pcb_blue"]', 'P["pcb_teal"]', "PCB colour set to Arduino teal, as drawn in the official A000067 full-pinout artwork (an earlier version used blue)."),
    "arduino-nano": ('P["pcb_blue"]', 'kit.mat("pcb_nano_green", (0.0, 0.25, 0.20), 0, .5)', "PCB colour set to teal-green, sampled from the product photo on page 1 of the A000005 datasheet (an earlier version used blue, which is the colour of many clones)."),
    "arduino-uno-r4-minima": ('P["pcb_teal"]', 'kit.mat("pcb_r4_blue", (0.015, 0.10, 0.26), 0, .5)', "PCB colour set to the blue of the ABX00080 datasheet photo (an earlier version used UNO R3 teal)."),
    "arduino-uno-r4-wifi": ('P["pcb_teal"]', 'kit.mat("pcb_r4wifi", (0.02, 0.03, 0.07), 0, .5)', "PCB colour set to the very dark navy of the ABX00087 datasheet photo (an earlier version used UNO R3 teal)."),
    "adafruit-feather-nrf52840-sense": ("colour=(0.02, 0.02, 0.025)", "colour=(0.002, 0.10, 0.46)", "PCB colour set to Adafruit blue, sampled from the product photo (the board is blue, not black)."),
    "adafruit-itsybitsy-nrf52840-express": ("colour=(0.02, 0.02, 0.025)", "colour=(0.002, 0.10, 0.46)", "PCB colour set to Adafruit blue, sampled from the product photo (the board is blue, not black)."),
    "adafruit-qt-py-esp32-s3": ("colour=(0.02, 0.02, 0.025)", "colour=(0.25, 0.03, 0.38)", "PCB colour set to the QT Py purple of the product photo (the board is purple, not black)."),
    "adafruit-qt-py-rp2040": ("colour=(0.02, 0.02, 0.025)", "colour=(0.25, 0.03, 0.38)", "PCB colour set to the QT Py purple of the product photo (the board is purple, not black)."),
    "lolin-d32": ("(0.1, 0.3, 0.6)", "(0.012, 0.012, 0.016)", "PCB colour set to black, as in the LOLIN product photo (an earlier version used light blue)."),
    "lolin-d32-pro": ("(0.1, 0.3, 0.6)", "(0.012, 0.012, 0.016)", "PCB colour set to black, as in the LOLIN product photo (an earlier version used light blue)."),
    "lolin-d1-mini": ("(0.1, 0.3, 0.6)", "(0.026, 0.127, 0.55)", "PCB colour made the deeper blue of the LOLIN pinout art / product (the earlier tint was too pale)."),
}
for _c in ("waveshare-esp32-c6-zero", "waveshare-esp32-s3-pico", "waveshare-rp2040-lcd-0-96", "waveshare-rp2040-plus",
           "waveshare-rp2040-tiny", "waveshare-rp2040-zero", "waveshare-rp2350-zero"):
    COLOURS[_c] = ("(0.03, 0.14, 0.42)", "(0.017, 0.107, 0.33)", "PCB blue darkened to match the Waveshare product photos (sampled mean about sRGB 35,92,155).")


def _colour(cid):
    old, new, note = COLOURS[cid]
    if _sub(cid, old, new):
        _notes(cid, note)


def _s2_source(cid):
    cj = R / cid / "component.json"
    d = json.loads(cj.read_text(encoding="utf-8"))
    hit = False
    for s in d["sources"]:
        if "product/4769" in s["url"]:
            s["label"] = "Adafruit product 5000: ESP32-S2 Feather, 4 MB flash + 2 MB PSRAM, STEMMA QT"
            s["url"] = "https://www.adafruit.com/product/5000"
            hit = True
    if hit:
        d["model_notes"] = d["model_notes"].rstrip() + " [W1 review] Source link corrected: product 4769 is Unexpected Maker's FeatherS2, not this board; the Adafruit ESP32-S2 Feather (ESP32-S2-MINI-2 module, STEMMA QT, reset and DFU buttons, NeoPixel) is product 5000. The Eagle file also holds a BME280 footprint (the BME280 variant is product 5303) which this model draws although product 5000 does not fit one."
        cj.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


# ------------------------------------------------------------------ later W1 additions (source: product photos / datasheets)
XIAO_EXTRA = {
    "seeed-xiao-rp2040": ('''# R (reset) and B (boot) buttons at the bottom corners, RGB LED between them (wiki photo of the XIAO RP2040, top view)
for nm_, x_ in (("reset_btn", -4.3), ("boot_btn", 4.3)):
    kit.box(nm_, 3.0, 2.0, 1.0, x_, -8.9, BT, P["steel"], 0.1)
    kit.cyl(nm_ + "_cap", 0.55, 0.3, x_, -8.9, BT + 1.0, P["ic"], 16)
kit.box("rgb_led", 1.6, 1.6, 0.6, 0.0, -8.9, BT, P["white"], 0.1)
''', "The reset (R) and boot (B) buttons and the RGB LED are placed from the Seeed wiki top-view photo (about 0.5 mm); their sizes (3.0 x 2.0 mm buttons) are approximate."),
    "seeed-xiao-esp32c3": ('''# B (boot) at the left, R (reset) at the right of the bottom edge, U.FL antenna connector between them (Seeed front pinout art)
for nm_, x_ in (("boot_btn", -4.3), ("reset_btn", 4.3)):
    kit.box(nm_, 3.0, 2.0, 1.0, x_, -8.9, BT, P["steel"], 0.1)
    kit.cyl(nm_ + "_cap", 0.55, 0.3, x_, -8.9, BT + 1.0, P["ic"], 16)
kit.box("ufl", 3.0, 3.0, 1.25, 0.0, -8.7, BT, P["steel"], 0.1)
''', "The boot (B) and reset (R) buttons and the U.FL antenna connector are placed from Seeed's front pinout art (about 0.5 mm); the button size (3.0 x 2.0 mm) is approximate, the U.FL body is the standard 3 x 3 x 1.25 mm."),
}


def _xiao(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "reset_btn" in t:
        return
    code, note = XIAO_EXTRA[cid]
    i = t.rindex("kit.export()")
    p.write_text(t[:i] + code + t[i:], encoding="utf-8")
    _notes(cid, note)


SPARKFUN_MODULE = '''# ESP32-WROOM-32D module (18 x 25.5 mm, shield over all but the 6.3 mm antenna end), antenna end 1 mm from the board edge (SparkFun product photo)
_modp = kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5)
_top = g["height"] / 2 - 1.0
kit.box("module_pcb", 18.0, 25.5, 0.8, 0, _top - 12.75, 1.6, _modp)
kit.box("rf_shield", 17.6, 19.2, 2.3, 0, _top - 6.3 - 9.6, 2.4, kit.mat("steel_mod", (0.72, 0.73, 0.75), 1, .38), 0.2)
fam.chip_text("ESP32-WROOM-32D", 1.2, 0, _top - 6.3 - 9.6, 4.71, 1.5708)
for _k in range(5):
    _u = _top - 0.9 - _k * 1.0
    kit.box("antenna", 11.0, 0.35, 0.03, 0, _u, 2.4, kit.mat("gold_mod", (0.9, 0.68, 0.32), 1, .3))
'''


def _sparkfun_thing(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "ESP32-WROOM-32D" in t:
        return
    i = t.rindex("kit.export()")
    p.write_text(t[:i] + SPARKFUN_MODULE + t[i:], encoding="utf-8")
    _notes(cid, "The WROOM module is now drawn as a silver shield over a 0.8 mm module PCB with a schematic antenna zone (module 18 x 25.5 mm, shield 19.2 mm long, i.e. a 6.3 mm antenna end, from the ESP32-WROOM-32D datasheet v2.8, Figure 8: module 18.00 x 25.50 x 3.10 mm; the 19.2 mm shield length is the shorter antenna-less body, (Figure 9)); its position (antenna end 1 mm from the board edge) is read off the SparkFun photo, and the antenna trace is only schematic. The black box from the Eagle package remains hidden inside it.")


def apply(cid):
    """Called by common.emit() after the files of `cid` were written."""
    if cid in IDS:
        _nucleo64(cid)
    elif cid == "nucleo-l432kc":
        _l432(cid)
    elif cid in BOARDS:
        _espdk(cid)
    if cid in COLOURS:
        _colour(cid)
    if cid in ADA_IDS:
        _ada(cid)
    if cid == "adafruit-feather-esp32-s2":
        _s2_source(cid)
    if cid in XIAO_EXTRA:
        _xiao(cid)
    if cid == "sparkfun-thing-plus-esp32":
        _sparkfun_thing(cid)
    import w9_review                      # second-pass fixes (module/sensor/board leftovers); no-op for other ids
    w9_review.apply(cid)
