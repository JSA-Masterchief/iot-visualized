"""Arduino Mega 2560 Rev3. Units: mm, Z up.
Board outline is about 98.2 x 52.7 mm: measured on the datasheet outline drawing (A000067 page 14), scaled from its printed
46 mm dimension. Not an exact value. Pin names and their order along each header are from the datasheet pin tables and the
pinout picture. Header pitch is 2.54 mm; the positions are measured off the drawing (about 0.5 mm accuracy). The 18-pin
column that holds the 5V and GND pins of D22-D53 is placed on the inner side (left column = LHS in the datasheet); the
Arduino's full-pinout PDF (page 3, D22-D53) confirms it: even pins D22-D52 in the inner column, odd pins D23-D53 at the board edge, +5V at the digital-header end. The chips, connectors,
LEDs, crystal, reset button and ICSP header are placed by eye from the pinout picture (approximate).
The shield headers are drawn as female housings (8.5 mm) over the pin positions, and the DC jack as a black barrel socket.
"""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 101.6, 53.34
OX, OY = 49.1, 26.35   # W9: corner frame of the first model kept; the outline below is the official 101.6 x 53.34 mm
board = kit.outline_board("pcb", [(47.42, 26.99), (49.96, 24.45), (49.96, 14.29), (52.5, 11.75), (52.5, -22.54), (49.96, -25.08), (49.96, -25.35), (49.926, -25.609), (49.826, -25.85), (49.667, -26.057), (49.46, -26.216), (49.219, -26.316), (48.96, -26.35), (-48.1, -26.35), (-48.359, -26.316), (-48.6, -26.216), (-48.807, -26.057), (-48.966, -25.85), (-49.066, -25.609), (-49.1, -25.35), (-49.1, 25.99), (-49.066, 26.249), (-48.966, 26.49), (-48.807, 26.697), (-48.6, 26.856), (-48.359, 26.956), (-48.1, 26.99)], BT, P["pcb_teal"])
for hx, hy in [(15.24, 50.8), (90.17, 50.8), (13.97, 2.54), (96.52, 2.54), (66.04, 35.56), (66.04, 7.62)]:
    x, y = hx - OX, hy - OY
    kit.drill(board, 1.6, x, y)
    kit.torus("hole_ring", 2.0, 0.2, x, y, BT, P["tin"])

for pid, x, y in [('D21_SCL', -30.3, 24.45), ('D20_SDA', -27.76, 24.45), ('AREF', -25.22, 24.45), ('GND_T', -22.68, 24.45), ('D13', -20.14, 24.45), ('D12', -17.6, 24.45), ('D11', -15.06, 24.45), ('D10', -12.52, 24.45), ('D9', -9.98, 24.45), ('D8', -7.44, 24.45), ('D7', -3.38, 24.45), ('D6', -0.84, 24.45), ('D5', 1.7, 24.45), ('D4', 4.24, 24.45), ('D3', 6.78, 24.45), ('D2', 9.32, 24.45), ('D1', 11.86, 24.45), ('D0', 14.4, 24.45), ('D14', 19.48, 24.45), ('D15', 22.02, 24.45), ('D16', 24.56, 24.45), ('D17', 27.1, 24.45), ('D18', 29.64, 24.45), ('D19', 32.18, 24.45), ('D20', 34.72, 24.45), ('D21', 37.26, 24.45), ('NC', -21.16, -23.81), ('IOREF', -18.62, -23.81), ('RESET', -16.08, -23.81), ('3V3', -13.54, -23.81), ('5V', -11.0, -23.81), ('GND_B1', -8.46, -23.81), ('GND_B2', -5.92, -23.81), ('VIN', -3.38, -23.81), ('A0', 1.7, -23.81), ('A1', 4.24, -23.81), ('A2', 6.78, -23.81), ('A3', 9.32, -23.81), ('A4', 11.86, -23.81), ('A5', 14.4, -23.81), ('A6', 16.94, -23.81), ('A7', 19.48, -23.81), ('A8', 24.56, -23.81), ('A9', 27.1, -23.81), ('A10', 29.64, -23.81), ('A11', 32.18, -23.81), ('A12', 34.72, -23.81), ('A13', 37.26, -23.81), ('A14', 39.8, -23.81), ('A15', 42.34, -23.81), ('5V_L', 44.88, 24.45), ('D22', 44.88, 21.91), ('D24', 44.88, 19.37), ('D26', 44.88, 16.83), ('D28', 44.88, 14.29), ('D30', 44.88, 11.75), ('D32', 44.88, 9.21), ('D34', 44.88, 6.67), ('D36', 44.88, 4.13), ('D38', 44.88, 1.59), ('D40', 44.88, -0.95), ('D42', 44.88, -3.49), ('D44', 44.88, -6.03), ('D46', 44.88, -8.57), ('D48', 44.88, -11.11), ('D50', 44.88, -13.65), ('D52', 44.88, -16.19), ('GND_L', 44.88, -18.73), ('5V_R', 47.42, 24.45), ('D23', 47.42, 21.91), ('D25', 47.42, 19.37), ('D27', 47.42, 16.83), ('D29', 47.42, 14.29), ('D31', 47.42, 11.75), ('D33', 47.42, 9.21), ('D35', 47.42, 6.67), ('D37', 47.42, 4.13), ('D39', 47.42, 1.59), ('D41', 47.42, -0.95), ('D43', 47.42, -3.49), ('D45', 47.42, -6.03), ('D47', 47.42, -8.57), ('D49', 47.42, -11.11), ('D51', 47.42, -13.65), ('D53', 47.42, -16.19), ('GND_R', 47.42, -18.73)]:
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.box("mouth", 1.0, 1.0, 0.05, x, y, BT + 8.5, P["gold"])
    kit.pin_anchor(pid, x, y, BT + 9.0)

# female shield headers (black housings 8.5 mm tall; each pin position above shows a gold contact opening)
for cx, cy, hw, hh in [(5.51, 24.45, 20.32, 2.54), (10.59, -23.81, 20.32, 2.54), (28.37, 24.45, 20.32, 2.54), (33.45, -23.81, 20.32, 2.54), (46.15, 2.86, 5.08, 45.72), (-18.87, 24.45, 25.4, 2.54), (-12.27, -23.81, 20.32, 2.54)]:
    kit.box("header", hw, hh, 8.5, cx, cy, BT, P["plastic"], 0.12)

for name, (x, y, sx, sy, sz) in {'mcu': (55.0, 27.0, 14.0, 14.0, 1.6), 'usb_chip': (20.0, 38.0, 7.0, 7.0, 1.2), 'usb': (1.7, 37.6, 16.0, 12.0, 10.0), 'power_jack': (3.8, 7.4, 14.4, 9.2, 10.0), 'reset': (7.5, 22.0, 4.0, 4.0, 2.0), 'crystal': (33.0, 36.0, 11.0, 4.0, 4.0), 'leds': (32.0, 46.0, 8.0, 2.0, 1.2), 'icsp': (70.0, 28.0, 5.1, 7.6, 2.5)}.items():
    mx, my = x - OX, y - OY
    color = P["ic"] if name in ("mcu", "usb_chip") else P["steel"] if name in ("usb", "reset") else P["plastic"] if name == "power_jack" else P["ic"]
    kit.box(name, sx, sy, sz, mx, my, BT, color, 0.1)
    if name == "power_jack":   # the round barrel opening on the outer face
        kit.cyl("power_jack_hole", 3.0, 0.3, mx - sx / 2 - 0.1, my, BT + sz / 2, P["ic"], 32, axis="X")
    kit.part_anchor(name, mx, my, BT + sz)
# W9 review: official Arduino Eagle outline, holes and header pads
kit.export()
