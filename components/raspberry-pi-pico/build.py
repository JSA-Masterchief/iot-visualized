"""Raspberry Pi Pico (RP2040). Units: mm.

From the Raspberry Pi Pico datasheet, 2. Mechanical specification: 51 x 21 x 1 mm PCB, 40 pins on
2.54 mm with rows 17.78 mm apart, four 2.1 mm holes 11.4 mm apart and 2 mm from the ends,
micro-USB overhanging the top edge by 1.3 mm. Pin order from the datasheet's pinout.
Chip positions are placed from photos (approximate).
"""
import kit

kit.start()
P = kit.palette()
pico_green = kit.mat("pico_green", (0.02, 0.28, 0.09), 0, .5)
BW, BH, BT = 21.0, 51.0, 1.0
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, pico_green)
for x in (-5.7, 5.7):
    for y in (-23.5, 23.5):
        kit.drill(board, 1.05, x, y)
        kit.torus("hole_ring", 1.4, 0.15, x, y, BT, P["tin"])

left = ["GP0", "GP1", "GND_3", "GP2", "GP3", "GP4", "GP5", "GND_8", "GP6", "GP7", "GP8", "GP9", "GND_13", "GP10",
        "GP11", "GP12", "GP13", "GND_18", "GP14", "GP15"]                                   # pins 1..20
right = ["GP16", "GP17", "GND_23", "GP18", "GP19", "GP20", "GP21", "GND_28", "GP22", "RUN", "GP26", "GP27",
         "AGND", "GP28", "ADC_VREF", "3V3", "3V3_EN", "GND_38", "VSYS", "VBUS"]               # pins 21..40
for side, names in (("L", left), ("R", right)):
    for i, pid in enumerate(names):
        if side == "L":
            x, y = -8.89, 24.13 - i * 2.54
        else:
            x, y = 8.89, -24.13 + i * 2.54
        out = -1 if side == "L" else 1
        kit.drill(board, 0.5, x, y)
        kit.box("castellation", 1.6, 1.6, 0.04, x + out * 0.3, y, BT, P["gold"])
        kit.cyl("pad", 0.8, 0.04, x, y, BT, P["gold"], 24)
        kit.male_pin(f"{side}{i}", x, y, BT, P["gold"], P["plastic"])
        kit.pin_anchor(pid, x + out * 3.6, y, BT + 0.8)
        kit.text(pid.split("_")[0] if pid.startswith("GND") else pid.replace("3V3_EN", "EN"), 0.62, x - out * 2.7, y, BT + 0.02, P["silk"])

kit.box("usb_micro", 8.0, 5.6, 2.6, 0, 25.5 + 1.3 - 2.8, BT, P["steel"], 0.15)
kit.box("usb_mouth", 6.6, 0.3, 1.6, 0, 26.75, BT + 0.5, P["ic"])
kit.part_anchor("usb", 0, 23.0, BT + 3.4)
kit.box("rp2040", 7.0, 7.0, 0.9, 0, -4.5, BT, P["ic"], 0.05)
kit.text("RP2040", 1.1, 0, -4.5, BT + 0.92, P["silk"])
kit.part_anchor("mcu", 0, -4.5, BT + 1.5)
kit.box("flash", 5.3, 5.3, 1.6, 0, -13.5, BT, P["ic"], 0.05)
kit.part_anchor("flash", 0, -13.5, BT + 2.2)
kit.box("bootsel", 3.6, 3.6, 1.4, -3.4, 13.8, BT, P["steel"], 0.15)
kit.cyl("bootsel_cap", 1.2, 0.7, -3.4, 13.8, BT + 1.4, P["white"], 24)
kit.text("BOOTSEL", 0.6, -3.4, 11.2, BT + 0.02, P["silk"])
kit.part_anchor("bootsel", -3.4, 13.8, BT + 2.6)
kit.box("led", 1.6, 0.8, 0.6, -5.5, 20.0, BT, P["green"], 0.05)
kit.part_anchor("led", -5.5, 20.0, BT + 1.0)
kit.box("smps", 3.0, 3.0, 1.0, 3.6, 13.0, BT, P["ic"], 0.05)
kit.box("inductor", 3.0, 3.0, 1.5, 3.6, 9.2, BT, P["plastic"], 0.3)
kit.part_anchor("smps", 3.6, 11.0, BT + 2.0)
kit.box("crystal", 3.2, 2.5, 0.8, 0, -18.5, BT, P["crystal"], 0.2)
kit.part_anchor("crystal", 0, -18.5, BT + 1.2)
for k in range(3):                                   # SWD debug pads at the bottom edge
    kit.cyl("swd", 0.8, 0.04, -2.54 + k * 2.54, -23.6, BT, P["gold"], 24)
kit.part_anchor("swd", 0, -23.6, BT + 0.8)
kit.text("Raspberry Pi Pico", 1.1, 0, -9.6, BT + 0.02, P["silk"])
kit.export()
