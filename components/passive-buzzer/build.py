"""Same Sky (CUI) CEM-1203(42) magnetic transducer. Units: mm. 12.0 mm diameter x 8.5 mm from the datasheet; pin spacing from KiCad Buzzer_12x9.5RM7.6 (approximate fit)."""
import kit
kit.start()
P = kit.palette()
kit.cyl("housing", 6.0, 8.5, 0, 0, 0, P["plastic"], 64)
kit.cyl("top", 5.6, 0.05, 0, 0, 8.5, kit.mat("matte", (0.05, 0.05, 0.05), 0, .9), 64)
kit.cyl("hole", 1.0, 0.1, 0, 0, 8.45, kit.mat("void", (0, 0, 0), 0, 1), 32)
kit.text("+", 2.0, 3.8, 0, 8.56, P["silk"])
kit.part_anchor("hole", 0, 0, 9.8)
kit.part_anchor("coil", -3.5, 0, 5.0)
for x, nm, ln in ((3.8, "PLUS", 14.0), (-3.8, "MINUS", 14.0)):
    kit.box(f"lead_{nm}", 0.6, 0.6, ln, x, 0, -ln + 0.3, P["gold"])
    kit.pin_anchor(nm, x, 0, -ln - 1.5)
kit.export()
