"""GL5528 photoresistor (LDR), 5 mm class. Units: mm.
5 mm-series body per the GL55 datasheet; lead spacing and head thickness approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("body", 2.55, 2.0, 0, 0, 0, kit.mat("ldr_ceramic", (0.92, 0.88, 0.8), 0, .6), 48)
kit.cyl("window", 2.3, 0.05, 0, 0, 2.0, kit.glass("ldr_resin", (0.95, 0.6, 0.25), 0.55), 48)
# the zig-zag CdS track
y = 1.5
for k in range(7):
    yy = -1.5 + k * 0.5
    kit.box("cds", 3.6 - (0.4 if k in (0, 6) else 0), 0.16, 0.02, 0, yy, 2.06, kit.mat("cds", (0.55, 0.2, 0.05), 0, .5))
for x in (-1.8, 1.8):
    kit.box("electrode", 0.5, 3.4, 0.02, x, 0, 2.06, P["tin"])
kit.part_anchor("track", 0, 0, 3.0)
for x, nm in ((-1.7, "L1"), (1.7, "L2")):
    kit.box(f"lead_{nm}", 0.5, 0.5, 20.0, x, 0, -20.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -21.5)
kit.export()
