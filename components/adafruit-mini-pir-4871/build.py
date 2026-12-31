"""Adafruit 4871 mini PIR. Units: mm. Lens diameter 13.8 mm from the page; board size and pin spacing approximate (0.1 inch)."""
import kit
kit.start()
P = kit.palette()
kit.box("pcb", 24.0, 17.0, 1.2, 0, 0, 0, kit.mat("pcb_k", (0.02, 0.02, 0.025), 0, .5))
kit.cyl("lens_base", 7.5, 3.0, 0, 0, 1.2, P["white"], 48)
kit.dome("lens", 6.9, 0, 0, 4.2, kit.mat("pir_lens", (0.95, 0.95, 0.92), 0, .5), 0.7)
kit.part_anchor("lens", 0, 0, 9.0)
kit.part_anchor("sensor", 0, 0, 2.0)
for i, nm in enumerate(("GND", "OUT", "VCC")):
    x = (i - 1) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, -7.0, 1.2, P["gold"], 20)
    kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, x, -7.0, -7.8, P["gold"], 0.05)
    kit.pin_anchor(nm, x, -10.5 - (i % 2) * 2.0, 1.4)
kit.export()
