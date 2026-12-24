"""ON Semiconductor 2N3055 NPN, TO-3 (TO-204AA) case. Units: mm. Pin order from the datasheet's case drawing (CASE 1-07,
style 1: pin 1 base, pin 2 emitter, case collector). Overall flange 39.37 mm long (datasheet reference) and 26.67 mm wide;
the height and pin circle are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("flange", 39.4, 26.7, 6.5, 0, 0, 0, P["steel"], 0.6)
kit.box("cap", 30.0, 20.0, 2.0, 0, 0, 6.5, P["steel"], 0.4)
kit.part_anchor("die", 0, 0, 9.0)
kit.part_anchor("cap", 0, 0, 7.5)
for x, nm in ((-10.9, "B"), (10.9, "E")):
    kit.cyl(f"pin_{nm}", 0.5, 12.0, x, 0, -12.0, P["tin"], 12)
    kit.pin_anchor(nm, x, 0, -13.5)
kit.pin_anchor("C", 0.0, 10.0, -1.0)
kit.export()
