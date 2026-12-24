"""HC-SR04 ultrasonic distance sensor. Units: mm.

From the Handson Technology HC-SR04 guide, 4.1 Mechanical Dimension:
  board 45 x 20 mm, 43 mm across the two transducers, 15 mm tall, mounting holes 40 mm apart.
Transducer diameter (16 mm) follows from 43 mm span with a 27 mm centre spacing; the hole
spacing across the short side, the crystal and the chips on the back are approximate.
"""
import kit

kit.start()
P = kit.palette()
BW, BH, BT = 45.0, 20.0, 1.6
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb_blue"])
for sx in (-20.0, 20.0):
    for sy in (-7.5, 7.5):
        kit.drill(board, 0.9, sx, sy)
        kit.torus("hole_ring", 1.2, 0.15, sx, sy, BT, P["tin"])

R, HT, CX = 8.0, 13.4, 13.5          # can radius, can height above the board (15 mm overall), centre x
for side, x in (("tx", -CX), ("rx", CX)):
    kit.cyl(f"{side}_can", R, HT, x, 1.0, BT, P["steel"], 64)
    kit.torus(f"{side}_lip", R - 0.25, 0.3, x, 1.0, BT + HT, P["steel"])
    kit.cyl(f"{side}_mesh", R - 0.55, 0.12, x, 1.0, BT + HT, P["mesh"], 64)
    kit.cyl(f"{side}_inner", R - 3.2, 0.06, x, 1.0, BT + HT + 0.12, P["plastic"], 48)
    kit.text("T" if side == "tx" else "R", 2.0, x, -7.8, BT + 0.02, P["silk"])
    kit.part_anchor(side, x, 1.0, BT + HT + 1.0)

kit.box("crystal", 10.8, 4.4, 3.6, 0, 6.0, BT, P["crystal"], 1.4)
kit.part_anchor("crystal", 0, 6.0, BT + 3.8)
kit.text("HC-SR04", 1.6, 0, 1.6, BT + 0.02, P["silk"])

# chips on the back: the 40 kHz driver and the echo amplifier (positions approximate)
for x, w, nm in ((-10.0, 5.0, "driver"), (2.0, 5.0, "amp"), (12.5, 4.0, "mcu")):
    kit.box(nm, w, 4.0, 1.5, x, -1.0, -1.5, P["ic"], 0.08)
kit.part_anchor("chips", 2.0, -1.0, -2.2)

names = ["VCC", "TRIG", "ECHO", "GND"]
for i, n in enumerate(names):
    x = -3.81 + i * 2.54
    y = -BH / 2 + 1.4
    kit.drill(board, 0.5, x, y)
    kit.cyl("pad", 0.85, 0.035, x, y, BT, P["tin"], 24)
    kit.side_pin(n, x, -BH / 2 + 0.2, 0.3, P["gold"], P["plastic"], -1, 9.0)
    kit.text(n, 0.85, x, y + 2.6, BT + 0.02, P["silk"], 1.5708)
    kit.pin_anchor(n, x, -BH / 2 - (12.0 if i % 2 == 0 else 15.5), 0.3)

kit.export()
