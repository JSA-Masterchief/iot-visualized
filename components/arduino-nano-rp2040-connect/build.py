"""Arduino Nano RP2040 Connect. Units: mm, Z up.
Board 43.18 x 17.77 mm, four 1.65 mm holes on a 40.64 x 15.24 mm grid, header rows 15.24 mm apart, 15 pins per row
at 2.54 mm pitch: exact, from the datasheet's mechanical drawing (ABX00053 datasheet, section 6). The USB end is +X.
Pin names and positions: from the board's full pinout PDF (ABX00053). Approximate: the RP2040, the NINA-W102 module,
the IMU, the micro-USB connector and the reset button, placed by eye from the board photo on the pinout."""
import kit
kit.start()
P = kit.palette()
BW, BH, BT = 43.18, 17.77, 1.6
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb_blue"])
for x in (-20.32, 20.32):
    for y in (-7.62, 7.62):
        kit.drill(board, 0.825, x, y)
        kit.torus("hole_ring", 1.2, 0.15, x, y, BT, P["tin"])

bottom = ["D1", "D0", "RESET_1", "GND_1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12"]
top = ["D13", "3V3", "AREF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "5V", "REC", "GND_2", "VIN"]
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
    kit.text(pid.split("_")[0], 0.7, x, y - 2.0, BT + 0.02, P["silk"], 1.5708)

kit.box("usb_micro", 5.6, 7.5, 3.0, 20.3, 0, BT, P["steel"], 0.2)
kit.part_anchor("usb", 20.3, 0, BT + 3.0)
kit.box("rp2040", 7.0, 7.0, 1.0, -1.4, -1.7, BT, P["ic"], 0.05)
kit.part_anchor("mcu", -1.4, -1.7, BT + 1.5)
kit.box("nina_module_pcb", 14.0, 10.0, 0.8, -14.1, 0, BT, kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5), 0.05)
kit.box("nina_w102", 10.2, 9.6, 1.4, -12.2, 0, BT + 0.8, P["steel"], 0.15)
for _k in range(5):
    kit.box("nina_pifa", 0.35, 8.0, 0.03, -20.4 + _k * 0.7, 0, BT + 0.8, kit.mat("gold_mod", (0.9, 0.68, 0.32), 1, .3))
kit.part_anchor("wifi", -12.2, 0, BT + 2.2)
kit.box("imu", 3.0, 2.5, 1.0, 8.3, -2.5, BT, P["ic"], 0.05)
kit.part_anchor("imu", 8.3, -2.5, BT + 1.0)
kit.box("reset_btn", 3.0, 3.0, 1.4, 12.5, 4.5, BT, P["steel"], 0.15)
kit.part_anchor("reset", 12.5, 4.5, BT + 1.6)
kit.text("NANO RP2040", 1.6, -8.0, 0.0, BT + 0.02, P["silk"])
# W9 review applied
kit.export()
