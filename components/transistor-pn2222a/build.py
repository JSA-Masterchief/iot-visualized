"""PN2222A NPN transistor, TO-92. Units: mm.
Lead spacing 1.27 mm from KiCad TO-92_Inline; pin order E-B-C from the onsemi datasheet."""
import kit
kit.start()
P = kit.palette()
kit.to92("body", 0.0, 0.0, P["ic"], P["tin"], "2222A")
kit.part_anchor("flat", 0, -1.2, 2.4)
for i, nm in enumerate(("E", "B", "C")):
    kit.pin_anchor(nm, -1.27 + i * 1.27, 0, -13.5 - (2.5 if i == 1 else 0))
kit.export()
