"""DFRobot Gravity SFA40 formaldehyde sensor (SEN0661). Units: mm. Z up, board bottom at z=0.
PCB 32 x 22 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's pin-table order: VCC (DC 3.3V-5.5V input), GND, SCL, SDA. The SFA40 sensing element is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("sfa_chip", 6.0, 6.0, 2.0, 0.0, 2.0, BT, P["mesh"], 0.2)
kit.part_anchor("sfa_chip", 0.0, 2.0, 3.6)
kit.export()
