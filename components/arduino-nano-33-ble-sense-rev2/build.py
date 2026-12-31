"""Arduino Nano 33 BLE Sense Rev2. Units: mm, Z up. Board outline, holes and header rows: exact (the vendor datasheet mechanical drawing). Other parts: approximate."""
import kit
kit.start()
P = kit.palette()
BW, BH, BT = 43.18, 17.78, 1.6
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb_blue"])
for x in (-20.32, 20.32):
    for y in (-7.62, 7.62):
        kit.drill(board, 0.825, x, y)
        kit.torus("hole_ring", 1.2, 0.15, x, y, BT, P["tin"])
bottom = ['D0', 'D1', 'RESET_1', 'GND_1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10', 'D11', 'D12']
top = ['D13', '3V3', 'AREF', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', '5V', 'RESET_2', 'GND_2', 'VIN']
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
kit.box("nina_b306", 15.0, 10.0, 2.2, -12.0, 0, BT, P["steel"], 0.15)
kit.part_anchor("mcu", -12.0, 0, BT + 2.6)
kit.box("usb_micro", 5.6, 7.5, 3.0, 20.3, 0, BT, P["steel"], 0.2)
kit.part_anchor("usb", 20.3, 0, BT + 3.4)
kit.box("reset_btn", 3.0, 3.0, 1.4, 11.0, 4.5, BT, P["steel"], 0.15)
kit.part_anchor("reset", 11.0, 4.5, BT + 1.7999999999999998)
kit.box("imu", 3.0, 2.5, 0.9, 4.0, -3.0, BT, P["ic"], 0.05)
kit.part_anchor("imu", 4.0, -3.0, BT + 1.3)
kit.box("env", 2.5, 2.5, 0.9, 0.0, 3.0, BT, P["ic"], 0.05)
kit.part_anchor("env", 0.0, 3.0, BT + 1.3)
kit.box("mic", 3.0, 2.0, 1.0, 5.0, 3.5, BT, P["steel"], 0.1)
kit.part_anchor("mic", 5.0, 3.5, BT + 1.4)
kit.text('NANO 33 BLE SENSE REV2', 1.6, -8.0, 0.0, BT + 0.02, P["silk"])
kit.export()
