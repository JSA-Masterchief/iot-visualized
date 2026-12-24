"""Aosong DHT11. Units: mm. Body 15.5 x 12 x 5.5 mm with 4 pins at 0.1 in (Adafruit DHT guide). Grille pattern approximate."""
import kit
kit.start()
P = kit.palette()
blue = kit.mat("dht11_blue", (0.15, 0.4, 0.8), 0, .5)
W, H, D = 12.0, 15.5, 5.5
kit.box("body", W, H, D, 0, 0, 0, blue, 0.35)
for r in range(5):
    for c in range(3):
        kit.box("slot", 2.2, 1.3, 0.2, -3.0 + c * 3.0, 4.8 - r * 2.3, D - 0.15, P["plastic"], 0.1)
kit.part_anchor("sensor", 0, 1.5, D + 1.0)
for i, nm in enumerate(["VDD", "DATA", "NC", "GND"]):
    x = -3.81 + i * 2.54
    kit.box(f"pin_{nm}", 0.6, 9.0, 0.25, x, -H / 2 - 4.5, 1.5, P["tin"])
    kit.pin_anchor(nm, x, -H / 2 - (11.5 if i % 2 == 0 else 15.0), 1.6)
kit.export()
