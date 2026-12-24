"""Songle SRD-05VDC-SL-C relay. Units: mm.
Body 19.1 x 15.5 x 15.3 mm (max) and the pin pattern (COM 1.4 mm from the edge, coil pins 2 mm in and
12 mm apart, contacts 12.2 mm further) from the Songle SRD datasheet. NO/NC sides follow the datasheet
wiring diagram, which does not say whether it is a top or bottom view."""
import kit
kit.start()
P = kit.palette()
blue = kit.mat("relay_blue", (0.04, 0.2, 0.62), 0, .45)
X0 = -19.1 / 2 + 1.4                       # COM x
kit.box("body", 19.1, 15.5, 15.3, 0, 0, 0, blue, 0.3)
t = kit.text("SONGLE", 2.0, 0, 3.5, 15.31, P["silk"])
kit.text("SRD-05VDC-SL-C", 1.25, 0, 0.5, 15.31, P["silk"])
kit.text("10A 250VAC", 1.1, 0, -2.2, 15.31, P["silk"])
kit.part_anchor("coil", X0 + 3.0, 0, 16.5)
kit.part_anchor("contacts", X0 + 14.2 - 2.0, 0, 16.5)
pins = {"COM": (X0, 0, 1.1), "COIL_1": (X0 + 2.0, 6.0, 0.6), "COIL_2": (X0 + 2.0, -6.0, 0.6),
        "NO": (X0 + 14.2, 6.0, 1.1), "NC": (X0 + 14.2, -6.0, 1.1)}
for nm, (x, y, w) in pins.items():
    kit.box(f"pin_{nm}", w, 0.4, 3.8, x, y, -3.8, P["tin"])
    kit.pin_anchor(nm, x, y, -6.0)
kit.export()
