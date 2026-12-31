"""DFRobot Gravity analog MQ-2 combustible gas sensor (SEN0127). Units: mm. Z up, board bottom at z=0.
Board 36.4 x 26.6 mm from the wiki's specification table. The three-pin header is on the -Y edge in the wiki's order:
1 Output, 2 5V, 3 GND. The metal sensing can is a cylinder placed by eye; the mesh cap is a flat block."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(36.4, 26.6, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['OUT', 'VCC', 'GND'], -2.54, -9.3, BT, direction='x', label_side=1, label_text={'OUT': 'Output', 'VCC': '5V', 'GND': 'GND'})
kit.cyl("gas_can", 6.5, 9.0, 0.0, 2.0, BT, P["steel"], 28)
kit.box("mesh_cap", 13.0, 13.0, 0.6, 0.0, 2.0, BT + 9.0, P["mesh"], 0.1)
kit.box("drive_ic", 4.0, 4.0, 1.0, 11.0, -2.0, BT, P["ic"], 0.1)
kit.part_anchor("sensing_element", 0.0, 2.0, 10.6)
kit.export()
