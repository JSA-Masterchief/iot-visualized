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
W, H = 98.2, 52.7
OX, OY = W / 2, H / 2
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_blue"])
for hx, hy in [(15.2, 50.4), (89.5, 50.4), (13.9, 2.5), (96.0, 2.5), (65.5, 35.3), (65.5, 7.5)]:
    x, y = hx - OX, hy - OY
    kit.drill(board, 1.6, x, y)
    kit.torus("hole_ring", 2.0, 0.2, x, y, BT, P["tin"])

for pid, x, y in [('D21_SCL', -29.97, 24.15), ('D20_SDA', -27.43, 24.15), ('AREF', -24.89, 24.15), ('GND_T', -22.35, 24.15), ('D13', -19.81, 24.15), ('D12', -17.27, 24.15), ('D11', -14.73, 24.15), ('D10', -12.19, 24.15), ('D9', -9.65, 24.15), ('D8', -7.11, 24.15), ('D7', -4.37, 24.15), ('D6', -1.83, 24.15), ('D5', 0.71, 24.15), ('D4', 3.25, 24.15), ('D3', 5.79, 24.15), ('D2', 8.33, 24.15), ('D1', 10.87, 24.15), ('D0', 13.41, 24.15), ('D14', 18.69, 24.15), ('D15', 21.23, 24.15), ('D16', 23.77, 24.15), ('D17', 26.31, 24.15), ('D18', 28.85, 24.15), ('D19', 31.39, 24.15), ('D20', 33.93, 24.15), ('D21', 36.47, 24.15), ('NC', -20.3, -23.85), ('IOREF', -17.76, -23.85), ('RESET', -15.22, -23.85), ('3V3', -12.68, -23.85), ('5V', -10.14, -23.85), ('GND_B1', -7.6, -23.85), ('GND_B2', -5.06, -23.85), ('VIN', -2.52, -23.85), ('A0', 1.0, -23.85), ('A1', 3.54, -23.85), ('A2', 6.08, -23.85), ('A3', 8.62, -23.85), ('A4', 11.16, -23.85), ('A5', 13.7, -23.85), ('A6', 16.24, -23.85), ('A7', 18.78, -23.85), ('A8', 23.8, -23.85), ('A9', 26.34, -23.85), ('A10', 28.88, -23.85), ('A11', 31.42, -23.85), ('A12', 33.96, -23.85), ('A13', 36.5, -23.85), ('A14', 39.04, -23.85), ('A15', 41.58, -23.85), ('5V_L', 44.4, 24.15), ('D22', 44.4, 21.61), ('D24', 44.4, 19.07), ('D26', 44.4, 16.53), ('D28', 44.4, 13.99), ('D30', 44.4, 11.45), ('D32', 44.4, 8.91), ('D34', 44.4, 6.37), ('D36', 44.4, 3.83), ('D38', 44.4, 1.29), ('D40', 44.4, -1.25), ('D42', 44.4, -3.79), ('D44', 44.4, -6.33), ('D46', 44.4, -8.87), ('D48', 44.4, -11.41), ('D50', 44.4, -13.95), ('D52', 44.4, -16.49), ('GND_L', 44.4, -19.03), ('5V_R', 46.9, 24.15), ('D23', 46.9, 21.61), ('D25', 46.9, 19.07), ('D27', 46.9, 16.53), ('D29', 46.9, 13.99), ('D31', 46.9, 11.45), ('D33', 46.9, 8.91), ('D35', 46.9, 6.37), ('D37', 46.9, 3.83), ('D39', 46.9, 1.29), ('D41', 46.9, -1.25), ('D43', 46.9, -3.79), ('D45', 46.9, -6.33), ('D47', 46.9, -8.87), ('D49', 46.9, -11.41), ('D51', 46.9, -13.95), ('D53', 46.9, -16.49), ('GND_R', 46.9, -19.03)]:
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.box("mouth", 1.0, 1.0, 0.05, x, y, BT + 8.5, P["gold"])
    kit.pin_anchor(pid, x, y, BT + 9.0)

# female shield headers (black housings 8.5 mm tall; each pin position above shows a gold contact opening)
for cx, cy, hw, hh in [(-11.41, -23.85, 20.32, 2.54), (9.89, -23.85, 20.32, 2.54), (32.69, -23.85, 20.32, 2.54), (-18.54, 24.15, 25.4, 2.54), (4.52, 24.15, 20.32, 2.54), (27.58, 24.15, 20.32, 2.54), (45.65, 2.56, 5.04, 45.72)]:
    kit.box("header", hw, hh, 8.5, cx, cy, BT, P["plastic"], 0.12)

for name, (x, y, sx, sy, sz) in {'mcu': (55.0, 27.0, 14.0, 14.0, 1.6), 'usb_chip': (20.0, 38.0, 7.0, 7.0, 1.2), 'usb': (1.7, 37.6, 16.0, 12.0, 10.0), 'power_jack': (3.8, 7.4, 14.4, 9.2, 10.0), 'reset': (7.5, 22.0, 4.0, 4.0, 2.0), 'crystal': (33.0, 36.0, 11.0, 4.0, 4.0), 'leds': (32.0, 46.0, 8.0, 2.0, 1.2), 'icsp': (70.0, 28.0, 5.1, 7.6, 2.5)}.items():
    mx, my = x - OX, y - OY
    color = P["ic"] if name in ("mcu", "usb_chip") else P["steel"] if name in ("usb", "reset") else P["plastic"] if name == "power_jack" else P["ic"]
    kit.box(name, sx, sy, sz, mx, my, BT, color, 0.1)
    if name == "power_jack":   # the round barrel opening on the outer face
        kit.cyl("power_jack_hole", 3.0, 0.3, mx - sx / 2 - 0.1, my, BT + sz / 2, P["ic"], 32, axis="X")
    kit.part_anchor(name, mx, my, BT + sz)
kit.export()
