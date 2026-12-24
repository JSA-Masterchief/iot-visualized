"""6 x 6 mm tactile switch (Omron B3F-1000). Units: mm.
Pin pattern 6.5 x 4.5 mm from KiCad SW_PUSH_6mm; 4.3 mm height from the B3F datasheet."""
import kit
kit.start()
P = kit.palette()
kit.box("base", 6.0, 6.0, 3.4, 0, 0, 0, P["plastic"], 0.15)
kit.box("cover", 6.0, 6.0, 0.25, 0, 0, 3.4, P["steel"])
kit.cyl("plunger", 1.75, 0.9, 0, 0, 3.4, kit.mat("ivory", (0.85, 0.8, 0.68), 0, .6), 40)
for sx in (-1, 1):
    for sy in (-1, 1):
        kit.cyl("cover_dimple", 0.5, 0.05, sx * 2.2, sy * 2.2, 3.65, P["tin"], 16)
kit.part_anchor("plunger", 0, 0, 5.2)
# pins: 1a/1b share one side (always connected), 2a/2b the other
for nm, x, y in (("1a", -3.25, 2.25), ("1b", 3.25, 2.25), ("2a", -3.25, -2.25), ("2b", 3.25, -2.25)):
    kit.box(f"leg_{nm}", 0.7, 0.3, 3.5, x, y, -3.4, P["tin"])
    kit.box(f"leg_{nm}_top", 0.7, 0.3, 1.2, x * 0.95, y, 0.2, P["tin"])
    kit.pin_anchor(nm, x + (-2.0 if x < 0 else 2.0), y, -4.5)
kit.part_anchor("contacts", 0, 0, 1.0)
kit.export()
