"""Same Sky TB001-500 series 5.0 mm pitch screw terminal, 2 poles. Units: mm. Pitch from the datasheet; the body and screw
sizes are approximate, and the pins are shown as straight board pins."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 10.0, 8.0, 8.0, 0, 0, 0, kit.mat("body", (0.1, 0.4, 0.75), 0, .5), 0.2)
for x, nm in ((-2.5, "P1"), (2.5, "P2")):
    kit.cyl(f"screw_{nm}", 1.0, 1.5, x, 0, 8.0, P["steel"], 24)
    kit.cyl(f"hole_{nm}", 1.8, 0.6, x, 0, 8.0, P["tin"], 24, axis="Z")
    kit.box(f"pin_{nm}", 0.8, 0.8, 9.0, x, 0, -9.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -10.5)
kit.part_anchor("body", 0, 0, 4.0)
kit.export()
