"""DHT22 / AM2302 temperature and humidity sensor (bare 4-pin part). Units: mm.

Body 15.1 x 25 x 7.7 mm with 4 pins at 0.1 in pitch (Adafruit DHT guide); pin order from the
Aosong datasheet. The grille pattern, the mounting hole and pin length are approximate.
"""
import kit

kit.start()
P = kit.palette()
W, H, D = 15.1, 25.0, 7.7
body = kit.box("body", W, H, D, 0, 0, 0, P["white"], 0.4)
kit.drill(body, 1.5, 0, H / 2 - 3.0)                       # mounting hole at the top
kit.part_anchor("mount", 0, H / 2 - 3.0, D + 1.0)

# front grille: rows of slots, dark behind them so they read as openings
cols, rows = 4, 6
sw, sh = 2.3, 1.5
gx0 = -(cols - 1) * 3.0 / 2
gy0 = H / 2 - 7.0
for r in range(rows):
    for c in range(cols):
        kit.box("slot", sw, sh, 0.2, gx0 + c * 3.0, gy0 - r * 2.4, D - 0.15, P["plastic"], 0.1)
kit.part_anchor("sensor", 0, gy0 - 6.0, D + 1.0)
kit.box("label_band", W - 2.0, 3.6, 0.05, 0, -H / 2 + 3.6, D, P["white"])
kit.text("DHT22", 1.6, 0, -H / 2 + 3.6, D + 0.06, P["ic"])

names = ["VDD", "DATA", "NC", "GND"]
for i, n in enumerate(names):
    x = -3.81 + i * 2.54
    kit.box(f"pin_{n}", 0.6, 9.0, 0.25, x, -H / 2 - 4.5, 2.0, P["tin"])
    kit.pin_anchor(n, x, -H / 2 - (11.5 if i % 2 == 0 else 15.0), 2.1)

kit.export()
