"""DFRobot Gravity analog TDS meter (SEN0244). Units: mm. Z up, board bottom at z=0, component side facing up.
Board 42 x 32 mm (wiki and the layout drawing), mounting holes 35 x 25 mm apart, about 3.2 mm diameter. The three
Gravity pads (GND, VCC, A) and the two probe pins are read from DFRobot's layout drawing, which labels the connector
'- + A'. The probe connector housing, the two chips and the connector housing are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[(17.5, 12.5), (-17.5, 12.5), (17.5, -12.5), (-17.5, -12.5)], hole_r=1.6)
kit.box("ph_housing", 7.5, 7.0, 5.0, 17.0, 0.0, BT, P["white"], 0.2)
kit.box("probe_housing", 7.0, 10.0, 6.0, -16.9, 0.2, BT, P["white"], 0.3)
kit.box("chip_a", 3.2, 8.6, 2.0, -4.2, -1.3, BT, P["ic"], 0.05)
kit.box("chip_b", 3.2, 8.6, 2.0, 4.4, -1.7, BT, P["ic"], 0.05)
fam.chip_text("TDS", 1.2, 0, 10.5, BT + 0.01)
kit.cyl("pad", 0.6, 0.04, 14.3, 2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 14.3, 0.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 14.3, -2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -12.5, 1.3, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -12.5, -1.3, BT, P["gold"], 20)
kit.pin_anchor("GND", 22.5, 2.0, BT + 0.8)
kit.pin_anchor("VCC", 22.5, 0.0, BT + 0.8)
kit.pin_anchor("A", 22.5, -2.0, BT + 0.8)
kit.pin_anchor("PROBE1", -21.5, 1.3, BT + 0.8)
kit.pin_anchor("PROBE2", -21.5, -1.3, BT + 0.8)
kit.part_anchor("gravity_connector", 17.0, 0.0, BT + 3.5)
kit.part_anchor("probe_connector", -16.9, 0.2, BT + 4.0)
kit.part_anchor("chips", 0.0, -1.5, BT + 2.5)
kit.export()
