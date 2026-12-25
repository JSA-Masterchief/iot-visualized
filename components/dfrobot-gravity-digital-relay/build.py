"""DFRobot Gravity digital 5 A relay module (DFR0017). Units: mm. Z up, board bottom at z=0, component side facing up.
Board 37.9 x 32.8 mm and corner holes about 3.2 mm across, 30 x 25 mm apart, from DFRobot's dimension drawing.
The four screw terminals (NC, NO, N/A, COM) are read from the drawing's labels. The three-pin Gravity connector
(-, +, D) is read from the same drawing. The relay body (about 15 x 18.5 mm) is the drawing's outline, and its
height is an assumption. The driver parts are not drawn."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.9, 32.8, BT, (0.02, 0.02, 0.025), holes=[(15.0, 12.5), (-15.0, 12.5), (15.0, -12.5), (-15.0, -12.5)], hole_r=1.6)
kit.box("relay", 15.0, 18.5, 15.0, -1.7, -0.65, BT, P["plastic"], 0.4)
fam.chip_text("RELAY", 1.2, -1.7, -0.65, BT + 15.01)
kit.box("terminal_block", 6.9, 15.4, 10.0, -13.6, 0.2, BT, kit.mat("term_green", (0.05, 0.35, 0.12), 0, .5), 0.3)
kit.box("gravity_housing", 4.5, 7.0, 5.0, 12.2, 0.0, BT, P["white"], 0.2)
kit.cyl("pad", 0.6, 0.04, 12.2, 2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 12.2, 0.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 12.2, -2.0, BT, P["gold"], 20)
for y in (6.0, 2.1, -1.8, -5.7):
    kit.cyl("screw", 1.4, 0.8, -13.6, y, BT + 10.0, P["steel"], 16)
kit.pin_anchor("GND", 16.5, 2.0, BT + 0.8)
kit.pin_anchor("VCC", 16.5, 0.0, BT + 0.8)
kit.pin_anchor("D", 16.5, -2.0, BT + 0.8)
kit.pin_anchor("NC", -19.5, 6.0, BT + 10.5)
kit.pin_anchor("NO", -19.5, 2.1, BT + 10.5)
kit.pin_anchor("NA", -19.5, -1.8, BT + 10.5)
kit.pin_anchor("COM", -19.5, -5.7, BT + 10.5)
kit.part_anchor("relay", -1.7, -0.65, BT + 17.0)
kit.part_anchor("terminal", -13.6, 0.2, BT + 12.0)
kit.part_anchor("gravity_connector", 12.2, 0.0, BT + 3.5)
kit.export()
