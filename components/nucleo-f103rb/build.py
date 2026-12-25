"""STM32 Nucleo-64 STM32F103RB (MB1136 layout). Units: mm, Z up.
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
PINS = [('IOREF', -24.13, -2.89), ('RESET', -24.13, -5.43), ('3V3', -24.13, -7.97), ('5V', -24.13, -10.51), ('GND_1', -24.13, -13.05), ('GND_2', -24.13, -15.59), ('VIN', -24.13, -18.13), ('A0', -24.13, -23.85), ('A1', -24.13, -26.39), ('A2', -24.13, -28.93), ('A3', -24.13, -31.47), ('A4', -24.13, -34.01), ('A5', -24.13, -36.55), ('D15', 24.13, 8.95), ('D14', 24.13, 6.41), ('AREF', 24.13, 3.87), ('GND_3', 24.13, 1.33), ('D13', 24.13, -1.21), ('D12', 24.13, -3.75), ('D11', 24.13, -6.29), ('D10', 24.13, -8.83), ('D9', 24.13, -11.37), ('D8', 24.13, -13.91), ('D7', 24.13, -18.45), ('D6', 24.13, -20.99), ('D5', 24.13, -23.53), ('D4', 24.13, -26.07), ('D3', 24.13, -28.61), ('D2', 24.13, -31.15), ('D1', 24.13, -33.69), ('D0', 24.13, -36.23)]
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
fam.chip_text("STM32F103RB", 1.0, X(437), Y(780), BT + 1.41)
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
