"""Adafruit 1824 phone-style 3x4 keypad. Units: mm. Overall size is NOT given on the product page; body about 70 x 50 mm is an estimate, key layout and pin positions approximate."""
import kit
kit.start()
P = kit.palette()
KEYS = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["*", "0", "#"]]
kit.box("panel", 48.0, 58.0, 8.0, 0, 0, 0, kit.mat("kp_dark", (0.05, 0.05, 0.055), 0, .5), 0.6)
for r, row in enumerate(KEYS):
    for c, k in enumerate(row):
        x, y = (c - 1) * 14.0, (1.5 - r) * 13.0
        kit.box(f"key_{r}{c}", 11.0, 10.0, 2.0, x, y, 8.0, kit.mat("kp_key", (0.07, 0.07, 0.075), 0, .45), 0.4)
        kit.text(k, 3.0, x, y, 10.05, P["silk"])
kit.part_anchor("keys", 0, 0, 11.0)
kit.part_anchor("matrix", 0, -29.0, 4.0)
kit.box("pin_C1", 0.64, 0.64, 11.0, 7.62, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("C1", 7.62, -34.0, -10.0)
kit.box("pin_C2", 0.64, 0.64, 11.0, 5.08, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("C2", 5.08, -37.0, -10.0)
kit.box("pin_C3", 0.64, 0.64, 11.0, 2.54, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("C3", 2.54, -34.0, -10.0)
kit.box("pin_R1", 0.64, 0.64, 11.0, 0.0, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("R1", 0.0, -37.0, -10.0)
kit.box("pin_R2", 0.64, 0.64, 11.0, -2.54, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("R2", -2.54, -34.0, -10.0)
kit.box("pin_R3", 0.64, 0.64, 11.0, -5.079999999999999, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("R3", -5.079999999999999, -37.0, -10.0)
kit.box("pin_R4", 0.64, 0.64, 11.0, -7.62, -31.0, -10.0, P["gold"], 0.05)
kit.pin_anchor("R4", -7.62, -34.0, -10.0)
kit.export()
