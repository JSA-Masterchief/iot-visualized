"""Energizer 522 alkaline 9 V battery. Units: mm. Maximum dimensions from the Energizer datasheet: 26.5 mm wide,
17.5 mm deep, 48.5 mm tall. The snap positions and the label are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 26.5, 17.5, 46.4, 0, 0, 0, kit.mat("jacket", (0.12, 0.12, 0.14), 0.1, .45), 0.6)
kit.box("cap", 18.0, 12.0, 2.1, 0, 0, 46.4, kit.mat("cap", (0.7, 0.7, 0.72), 1, .35), 0.2)
kit.text("9V  ALKALINE", 2.4, 0, 0, 46.4, kit.mat("ink", (0.9, 0.9, 0.9), 0, .6))
kit.part_anchor("body", 0, 0, 25.0)
kit.cyl("snap_minus", 1.8, 1.0, -5.0, 0, 48.5, P["steel"], 24)
kit.cyl("snap_plus", 1.8, 1.0, 5.0, 0, 48.5, P["steel"], 24)
kit.pin_anchor("MINUS", -5.0, 0, 50.5)
kit.pin_anchor("PLUS", 5.0, 0, 50.5)
kit.export()
