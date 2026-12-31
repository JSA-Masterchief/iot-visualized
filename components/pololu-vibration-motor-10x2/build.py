"""Pololu shaftless vibration motor 10.0 x 2.0 mm. Units: mm. Diameter and height from the Pololu page; lead length approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("disc", 5.0, 2.0, 0, 0, 0, P["steel"], 48)
kit.box("adhesive", 10.0 - 1.0, 10.0 - 1.0, 0.2, 0, 0, -0.2, kit.mat("vib_tape", (0.9, 0.9, 0.85), 0, .6))
kit.part_anchor("disc", 0, 0, 2.0 + 0.5)
kit.cyl("wire_A", 0.4, 25.0, 5.0 + 12.5, -1.2, 2.0 / 2, kit.mat("w_a", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
kit.cyl("wire_B", 0.4, 25.0, 5.0 + 12.5, 1.2, 2.0 / 2, kit.mat("w_b", (0.05, 0.05, 0.05), 0, .5), 12, axis="X")
kit.pin_anchor("LEAD_A", 5.0 + 26.0, -1.2, 2.0 / 2)
kit.pin_anchor("LEAD_B", 5.0 + 26.0, 1.2, 2.0 / 2)
kit.export()
