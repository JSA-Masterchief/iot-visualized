"""Arduino UNO R3. Units: mm.

Coordinates below are written in the KiCad footprint's frame (kx, ky) and mapped with
X = kx - 6.35, Y = ky - 24.13, which puts the digital header along the top edge and the
USB jack on the left, the way the board is usually pictured.

  outline + header pads : KiCad Module.pretty/Arduino_UNO_R3.kicad_mod
  mounting holes        : Arduino UNO R3 datasheet (A000066), 5.4 Board Outline & Mounting Holes
  chips, LEDs, button   : placed from photos (approximate)
"""
import kit

kit.start()
P = kit.palette()
BT = 1.6
def X(kx): return kx - 6.35
def Y(ky): return ky - 24.13

outline = [(-27.94, -2.54), (38.1, -2.54), (38.1, 0), (40.64, 2.54), (40.64, 35.31),
           (38.1, 37.85), (38.1, 49.28), (36.58, 50.8), (-27.94, 50.8)]
board = kit.outline_board("pcb", [(X(a), Y(b)) for a, b in outline], BT, kit.mat("pcb_r4_blue", (0.015, 0.10, 0.26), 0, .5))
for kx, ky in ((-12.7, 48.26), (-13.97, 0.0), (38.1, 33.02), (38.1, 5.08)):   # 3.2 mm holes
    kit.drill(board, 1.6, X(kx), Y(ky))
    kit.torus("hole_ring", 1.9, 0.18, X(kx), Y(ky), BT, P["tin"])

# ---- headers: (pad x positions, row y, pin ids, label text)
power = ["NC", "IOREF", "RESET", "3V3", "5V", "GND_1", "GND_2", "VIN"]
analog = ["A0", "A1", "A2", "A3", "A4", "A5"]
dig_lo = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]            # pads 15..22, x 35.56 -> 17.78
dig_hi = ["D8", "D9", "D10", "D11", "D12", "D13", "GND_3", "AREF", "SDA", "SCL"]   # pads 23..32
rows = [
    ("power", [i * 2.54 for i in range(8)], 0.0, power, -1),
    ("analog", [22.86 + i * 2.54 for i in range(6)], 0.0, analog, -1),
    ("digital_lo", [35.56 - i * 2.54 for i in range(8)], 48.26, dig_lo, 1),
    ("digital_hi", [13.72 - i * 2.54 for i in range(10)], 48.26, dig_hi, 1),
]
for name, xs, ky, ids, out in rows:
    kit.female_header(name, [X(x) for x in xs], Y(ky), BT, P["plastic"], P["gold"])
    for k, (kx, pid) in enumerate(zip(xs, ids)):
        stagger = 3.2 if k % 2 == 0 else 6.4        # alternate label rows so neighbours never overlap
        kit.pin_anchor(pid, X(kx), Y(ky) + out * stagger, BT + 9.0)
        label = pid.split("_")[0]
        kit.text(label, 0.95, X(kx), Y(ky) - out * 2.6, BT + 0.02, P["silk"], 1.5708)


# ---- UNO R4 Minima: USB-C, RA4M1 in a 64-pin LQFP, no second USB chip (approximate placement)
kit.box("usb_c", 9.0, 7.5, 3.2, X(-26.3), Y(35.5), BT, P["steel"], 1.2)
kit.box("usb_c_mouth", 0.3, 6.0, 1.6, X(-30.85), Y(35.5), BT + 0.8, P["plastic"])
kit.part_anchor("usb", X(-26.0), Y(35.5), BT + 4.0)
kit.box("dc_jack", 29.84 - 16.51, 9.53 - 0.64, 11.0, X((-29.84 - 16.51) / 2), Y((0.64 + 9.53) / 2), BT, P["plastic"], 0.4)
kit.part_anchor("jack", X(-23.0), Y(5.08), BT + 11.6)
kit.box("ra4m1", 10.0, 10.0, 1.4, X(18.0), Y(14.0), BT, P["ic"], 0.1)
for k in range(16):
    for s in (-1, 1):
        kit.box("lqfp_leg", 0.25, 1.0, 0.15, X(18.0) - 3.75 + k * 0.5, Y(14.0) + s * 5.5, BT, P["tin"])
        kit.box("lqfp_leg", 1.0, 0.25, 0.15, X(18.0) + s * 5.5, Y(14.0) - 3.75 + k * 0.5, BT, P["tin"])
kit.text("RA4M1", 1.4, X(18.0), Y(14.0), BT + 1.42, P["silk"])
kit.part_anchor("mcu", X(18.0), Y(14.0), BT + 2.4)
kit.box("reset_btn", 3.0, 4.0, 1.6, X(-22.0), Y(45.7), BT, P["steel"], 0.2)
kit.part_anchor("reset", X(-22.0), Y(45.7), BT + 2.4)
kit.box("buck", 3.0, 3.0, 1.0, X(-8.0), Y(6.0), BT, P["ic"], 0.05)
kit.box("inductor", 4.0, 4.0, 2.0, X(-2.5), Y(6.0), BT, P["plastic"], 0.3)
kit.part_anchor("regulator", X(-5.0), Y(6.0), BT + 3.0)
for i, (txt, m) in enumerate((("L", P["amber"]), ("TX", P["amber"]), ("RX", P["amber"]))):
    kit.box(f"led_{txt}", 1.6, 0.8, 0.6, X(4.5), Y(41.5 - i * 2.2), BT, m, 0.05)
kit.part_anchor("leds", X(4.5), Y(39.3), BT + 1.0)
for r in range(3):
    for c in range(2):
        kit.box("icsp", 2.5, 2.5, 2.5, X(35.0 + c * 2.54), Y(21.6 + r * 2.54), BT, P["plastic"], 0.15)
        kit.box("icsp_pin", 0.64, 0.64, 8.5, X(35.0 + c * 2.54), Y(21.6 + r * 2.54), BT, P["gold"], 0.06)
kit.part_anchor("icsp", X(36.3), Y(24.1), BT + 8.8)
kit.text("UNO R4", 3.6, X(18.0), Y(30.0), BT + 0.02, P["silk"])
kit.export()
