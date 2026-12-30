"""Adafruit 419 membrane 3x4 keypad. Units: mm. 70 x 77 x 1 mm from the page; the tail and key marks are approximate."""
import kit
kit.start()
P = kit.palette()
KEYS = [['1', '2', '3'], ['4', '5', '6'], ['7', '8', '9'], ['*', '0', '#']]
W, D, T = 70.0, 77.0, 1.0
kit.box("panel", W, D, T, 0, 0, 0, kit.mat("kp_membrane", (0.1, 0.1, 0.11), 0, .6), 0.6)
n_r, n_c = len(KEYS), len(KEYS[0])
px, py = 17.0, 15.5
for r, row in enumerate(KEYS):
    for c, k in enumerate(row):
        x = (c - (n_c - 1) / 2) * px
        y = ((n_r - 1) / 2 - r) * py
        kit.box(f"key_{r}{c}", 13.0, 12.0, 1.2, x, y, T, kit.mat("kp_mem_key", (0.75, 0.2, 0.15), 0, .4), 0.3)
        kit.text(k, 3.0, x, y, T + 1.25, P["silk"])
kit.part_anchor("keys", 0, 0, T + 2.5)
kit.part_anchor("matrix", 0, -D / 2 + 3.0, T / 2)
kit.box("pin_R1", 0.64, 0.64, 11.0, -7.62, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("R1", -7.62, -45.0, -10.5)
kit.box("pin_R2", 0.64, 0.64, 11.0, -5.08, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("R2", -5.08, -48.0, -10.5)
kit.box("pin_R3", 0.64, 0.64, 11.0, -2.54, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("R3", -2.54, -45.0, -10.5)
kit.box("pin_R4", 0.64, 0.64, 11.0, 0.0, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("R4", 0.0, -48.0, -10.5)
kit.box("pin_C1", 0.64, 0.64, 11.0, 2.54, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("C1", 2.54, -45.0, -10.5)
kit.box("pin_C2", 0.64, 0.64, 11.0, 5.079999999999999, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("C2", 5.079999999999999, -48.0, -10.5)
kit.box("pin_C3", 0.64, 0.64, 11.0, 7.62, -42.0, -10.5, P["gold"], 0.05)
kit.pin_anchor("C3", 7.62, -45.0, -10.5)
kit.export()
