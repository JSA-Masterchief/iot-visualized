"""DFRobot Gravity lab-grade analog pH sensor kit (SEN0161), signal board only. Units: mm. Z up, board bottom at z=0.
Board 42 x 32 mm from DFRobot's layout drawing (the wiki says 43 x 32 mm; the drawing is used). Gravity pads
(-, +, A) at 2.0 mm pitch on the right edge, read from the layout drawing. The BNC probe connector, the gain
potentiometer and the power LED are placed by eye from the same drawing. The BNC probe itself is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[(17.4, 12.4), (17.4, -12.4)], hole_r=1.6)
kit.box("bnc", 14.2, 14.9, 9.0, -15.2, 0.85, BT, kit.mat("bnc_steel", (0.6, 0.6, 0.62), 1, .35), 0.6)
kit.box("gain_pot", 10.2, 5.1, 3.5, -13.2, 11.3, BT, P["ic"], 0.2)
kit.box("power_led", 1.6, 0.8, 0.6, 5.3, 13.3, BT, P["green"], 0.05)
kit.box("gravity_housing", 4.5, 7.0, 5.0, 13.9, 0.0, BT, P["white"], 0.2)
fam.chip_text("pH meter", 1.2, 0, -10.0, BT + 0.01)
kit.cyl("pad", 0.6, 0.04, 13.9, 2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 13.9, 0.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 13.9, -2.0, BT, P["gold"], 20)
kit.pin_anchor("GND", 22.5, 2.0, BT + 0.8)
kit.pin_anchor("VCC", 22.5, 0.0, BT + 0.8)
kit.pin_anchor("A", 22.5, -2.0, BT + 0.8)
kit.part_anchor("bnc", -15.2, 0.85, BT + 6.0)
kit.part_anchor("gain_pot", -13.2, 11.3, BT + 3.0)
kit.part_anchor("power_led", 5.3, 13.3, BT + 1.5)
kit.part_anchor("gravity_connector", 13.9, 0.0, BT + 3.5)
kit.export()
