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
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb_blue"])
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


# Nano Every: micro-USB, ATmega4809 and an ATSAMD11 USB bridge (approximate placement)
kit.box("usb_micro", 7.5, 5.6, 2.6, 19.6, 0, BT, P["steel"], 0.15)
kit.part_anchor("usb", 19.0, 0, BT + 3.6)
kit.box("atmega4809", 7.0, 7.0, 1.0, 3.5, 0, BT, P["ic"], 0.05)
kit.text("4809", 1.4, 3.5, 0, BT + 1.02, P["silk"])
kit.part_anchor("mcu", 3.5, 0, BT + 1.6)
kit.box("samd11", 3.0, 3.0, 0.8, 11.5, -3.5, BT, P["ic"], 0.05)
kit.part_anchor("usbchip", 11.5, -3.5, BT + 1.4)
kit.box("reset_btn", 3.0, 3.6, 1.6, -6.0, 0, BT, P["steel"], 0.15)
kit.part_anchor("reset", -6.0, 0, BT + 2.6)
for j, (m, t) in enumerate(((P["amber"], "L"), (P["green"], "PWR"))):
    kit.box(f"led_{t}", 1.6, 0.8, 0.6, -10.5, 1.5 - j * 2.5, BT, m, 0.05)
kit.part_anchor("leds", -10.5, 0, BT + 1.2)
kit.box("regulator", 3.0, 3.0, 1.0, -13.5, -3.0, BT, P["ic"], 0.05)
kit.part_anchor("regulator", -13.5, -3.0, BT + 1.8)
kit.text("NANO EVERY", 1.6, -8.0, -4.6, BT + 0.02, P["silk"])
kit.export()
