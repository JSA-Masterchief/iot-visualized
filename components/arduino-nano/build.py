"""Arduino Nano (classic, ATmega328P). Units: mm.

Board 43.2 x 18 mm, four 1.8 mm holes on a 40.64 x 15.24 mm grid, header rows 15.24 mm apart
(Arduino Nano datasheet A000005, 6 Mechanical Information). Pad positions from KiCad's
Module.pretty/Arduino_Nano.kicad_mod, mapped X = ky - 17.78, Y = kx - 7.62 (USB on the right).
Chips, button, LEDs and the ICSP header are placed from photos (approximate).
"""
import kit

kit.start()
P = kit.palette()
BW, BH, BT = 43.2, 18.0, 1.6
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, kit.mat("pcb_nano_green", (0.0, 0.25, 0.20), 0, .5))
for x in (-20.32, 20.32):
    for y in (-7.62, 7.62):
        kit.drill(board, 0.9, x, y)
        kit.torus("hole_ring", 1.25, 0.15, x, y, BT, P["tin"])

bottom = ["D1", "D0", "RESET_1", "GND_1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12"]   # pads 1..15
top = ["D13", "3V3", "AREF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "5V", "RESET_2", "GND_2", "VIN"]       # pads 16..30
for i, pid in enumerate(bottom):
    x, y = i * 2.54 - 17.78, -7.62
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.male_pin(f"b{i}", x, y, BT, P["gold"], P["plastic"])
    kit.pin_anchor(pid, x, y - (3.0 if i % 2 == 0 else 6.0), BT + 0.8)
    kit.text(pid.split("_")[0].replace("RESET", "RST"), 0.7, x, y + 2.0, BT + 0.02, P["silk"], 1.5708)
for i, pid in enumerate(top):
    x, y = 17.78 - i * 2.54, 7.62
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.male_pin(f"t{i}", x, y, BT, P["gold"], P["plastic"])
    kit.pin_anchor(pid, x, y + (3.0 if i % 2 == 0 else 6.0), BT + 0.8)
    kit.text(pid.split("_")[0].replace("RESET", "RST"), 0.7, x, y - 2.0, BT + 0.02, P["silk"], 1.5708)

# mini-B USB overhanging the right end (KiCad Fab outline ky 31.75..41.91, kx 3.81..11.43)
kit.box("usb_mini", 9.0, 7.6, 3.9, 19.8, 0, BT, P["steel"], 0.2)
kit.box("usb_mouth", 0.3, 6.2, 2.2, 24.35, 0, BT + 0.8, P["ic"])
kit.part_anchor("usb", 19.0, 0, BT + 4.6)

# ATmega328P (TQFP-32, 7 x 7 mm), turned 45 degrees as on the board
mcu = kit.box("atmega328p", 7.0, 7.0, 1.0, 3.5, 0, BT, P["ic"], 0.05)
mcu.rotation_euler[2] = 0.7854
for k in range(8):
    for s in (-1, 1):
        for horiz in (True, False):
            dx, dy = (-2.8 + k * 0.8, s * 4.3) if horiz else (s * 4.3, -2.8 + k * 0.8)
            leg = kit.box("tqfp_leg", 0.35 if horiz else 1.2, 1.2 if horiz else 0.35, 0.15, 3.5 + dx, dy, BT, P["tin"])
            leg.rotation_euler[2] = 0.7854
            leg.location.x, leg.location.y = 3.5 + (dx * 0.7071 - dy * 0.7071), (dx * 0.7071 + dy * 0.7071)
kit.part_anchor("mcu", 3.5, 0, BT + 1.6)

kit.box("reset_btn", 3.0, 3.6, 1.6, -6.0, 0, BT, P["steel"], 0.15)
kit.cyl("reset_cap", 0.9, 0.6, -6.0, 0, BT + 1.6, P["white"], 24)
kit.part_anchor("reset", -6.0, 0, BT + 2.6)
for j, (m, t) in enumerate(((P["amber"], "TX"), (P["amber"], "RX"), (P["green"], "PWR"), (P["amber"], "L"))):
    kit.box(f"led_{t}", 1.6, 0.8, 0.6, -10.5, 3.0 - j * 2.0, BT, m, 0.05)
kit.part_anchor("leds", -10.5, 0, BT + 1.2)
for r in range(3):
    for c in range(2):
        x, y = -17.3 + c * 2.54, -2.54 + r * 2.54
        kit.box("icsp", 2.5, 2.5, 2.5, x, y, BT, P["plastic"], 0.15)
        kit.box("icsp_pin", 0.64, 0.64, 8.0, x, y, BT, P["gold"], 0.06)
kit.part_anchor("icsp", -16.0, 0, BT + 8.4)
kit.box("crystal", 3.2, 2.5, 0.8, 11.0, 4.0, BT, P["crystal"], 0.2)
kit.part_anchor("clock", 11.0, 4.0, BT + 1.2)
# USB-serial chip and the regulator are on the bottom side
kit.box("usb_serial", 5.3, 5.3, 1.2, 8.0, 0, -1.2, P["ic"], 0.05)
kit.box("regulator", 6.5, 3.5, 1.6, -4.0, 0, -1.6, P["ic"], 0.1)
kit.part_anchor("underside", 2.0, 0, -2.4)
kit.text("NANO", 2.2, -12.0, -3.5, BT + 0.02, P["silk"])
kit.export()
