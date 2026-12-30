"""Adafruit 3844 4x4 matrix keypad. Units: mm. Overall 69.0 x 65.5 x 9.7 mm from the page; key size and header position approximate."""
import kit
kit.start()
P = kit.palette()
KEYS = [['1', '2', '3', 'A'], ['4', '5', '6', 'B'], ['7', '8', '9', 'C'], ['*', '0', '#', 'D']]
W, D, T = 69.0, 65.5, 8.0
kit.box("panel", W, D, T, 0, 0, 0, kit.mat("kp_dark", (0.05, 0.05, 0.055), 0, .5), 0.6)
n_r, n_c = len(KEYS), len(KEYS[0])
px, py = 15.5, 14.5
for r, row in enumerate(KEYS):
    for c, k in enumerate(row):
        x = (c - (n_c - 1) / 2) * px
        y = ((n_r - 1) / 2 - r) * py
        kit.box(f"key_{r}{c}", 12.0, 11.0, 1.2, x, y, T, kit.mat("kp_key", (0.07, 0.07, 0.075), 0, .45), 0.3)
        kit.text(k, 3.0, x, y, T + 1.25, P["silk"])
kit.part_anchor("keys", 0, 0, T + 2.5)
kit.part_anchor("matrix", 0, -D / 2 + 3.0, T / 2)
kit.box("pin_C1", 0.64, 0.64, 11.0, -8.89, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("C1", -8.89, -37.5, -10.0)
kit.box("pin_C2", 0.64, 0.64, 11.0, -6.3500000000000005, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("C2", -6.3500000000000005, -40.5, -10.0)
kit.box("pin_C3", 0.64, 0.64, 11.0, -3.8100000000000005, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("C3", -3.8100000000000005, -37.5, -10.0)
kit.box("pin_C4", 0.64, 0.64, 11.0, -1.2700000000000005, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("C4", -1.2700000000000005, -40.5, -10.0)
kit.box("pin_R1", 0.64, 0.64, 11.0, 1.2699999999999996, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("R1", 1.2699999999999996, -37.5, -10.0)
kit.box("pin_R2", 0.64, 0.64, 11.0, 3.8099999999999987, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("R2", 3.8099999999999987, -40.5, -10.0)
kit.box("pin_R3", 0.64, 0.64, 11.0, 6.35, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("R3", 6.35, -37.5, -10.0)
kit.box("pin_R4", 0.64, 0.64, 11.0, 8.89, -34.5, -10.0, P["gold"], 0.05)
kit.pin_anchor("R4", 8.89, -40.5, -10.0)
kit.export()
