"""Philips / NXP BAT85 (2000 May 25 product specification), SOD68 (DO-34). Units: mm. Body size from the SOD68 table (3.04 mm max long, 1.6 mm max dia); lead spacing approximate (the sheet suggests 5.08 mm pitch mounting, drawn wider here for visibility)."""
import kit
kit.start()
P = kit.palette()
Z = 0.8 + 0.5
kit.axial("body", 3.04, 0.8, 7.62, Z, kit.mat("body", (0.85, 0.88, 0.9), 0, .45), P["tin"], 0.2)
kit.band("band", 1.02, 0.8200000000000001, 0.5, Z, kit.mat("band", (0.02, 0.02, 0.02), 0.3, .45))
kit.part_anchor("band", 1.02, 0, Z + 0.8 + 1.0)
kit.part_anchor("die", -0.6, 0, Z + 0.8 + 1.0)
kit.pin_anchor("A", -3.81, 0, -6.5)
kit.pin_anchor("K", 3.81, 0, -6.5)
kit.export()
