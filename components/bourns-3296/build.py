"""Bourns 3296 Square Trimpot, 3/8 in (9.5 mm) square, top adjust (3296W) and side adjust (3296X) styles.
Units: mm. Three in-line pins at 2.54 mm (the drawing states all pins in-line on 2.54 mm centres). Pin 1 is at the right
in the front view, pin 3 at the left, from the circled numbers on the drawing. Body height and the adjust screw are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 9.5, 9.5, 4.8, 0, 0, 2.0, kit.mat("body", (0.9, 0.7, 0.2), 0, .4), 0.2)
kit.cyl("screw", 1.5, 0.8, 0, 0, 6.8, kit.mat("screw", (0.1, 0.1, 0.1), 0, .5), 20)
kit.part_anchor("wiper_track", 0, 0, 5.0)
kit.part_anchor("screw", 0, 0, 7.5)
for x, nm in ((2.54, "P1"), (0.0, "P2"), (-2.54, "P3")):
    kit.box(f"pin_{nm}", 0.5, 0.5, 8.0, x, 0, -4.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -4.5)
kit.export()
