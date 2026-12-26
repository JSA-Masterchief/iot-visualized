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
top = ["D13", "3V3", "B0", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "VBUS", "B1", "GND_2", "VIN"]       # pads 16..30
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


# Nano ESP32: USB-C, the u-blox NORA-W106 module (ESP32-S3) with its antenna (approximate placement)
kit.box("usb_c", 9.0, 7.4, 3.2, 19.4, 0, BT, P["steel"], 1.2)
kit.part_anchor("usb", 19.0, 0, BT + 4.0)
kit.box("nora_w106_pcb", 14.3, 10.4, 0.5, -14.4, 0, BT, kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5), 0.05)
kit.box("nora_w106", 10.4, 9.5, 1.4, -12.85, 0, BT + 0.5, P["steel"], 0.2)
kit.text("NORA-W106", 0.9, -12.85, 0, BT + 1.92, P["ic"])
for _k in range(5):
    kit.box("nora_antenna", 0.35, 8.0, 0.03, -20.9 + _k * 0.65, 0, BT + 0.5, kit.mat("gold_mod", (0.9, 0.68, 0.32), 1, .3))
kit.part_anchor("module", -12.85, 0, BT + 2.0)
kit.box("flash", 4.0, 3.0, 0.8, 8.5, -3.5, BT, P["ic"], 0.05)
kit.box("rgb_led", 1.0, 1.0, 0.5, 8.5, 3.5, BT, kit.mat("led_white", (0.9, 0.9, 0.9), 0, .3), 0.05)
kit.part_anchor("rgb", 8.5, 3.5, BT + 1.0)
kit.box("buck", 3.0, 3.0, 1.0, -3.0, -2.5, BT, P["ic"], 0.05)
kit.part_anchor("regulator", -3.0, -2.5, BT + 1.8)
kit.box("reset_btn", 3.0, 3.6, 1.6, 12.5, 4.5, BT, P["steel"], 0.15)
kit.part_anchor("reset", 12.5, 4.5, BT + 2.6)
kit.text("NANO ESP32", 1.6, -12.0, 4.6, BT + 0.02, P["silk"])
# W9 review applied
kit.export()
