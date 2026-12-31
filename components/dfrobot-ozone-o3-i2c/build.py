"""DFRobot Gravity I2C electrochemical ozone sensor, 0 to 10 ppm (SEN0321). Units: mm. Z up, board bottom at z=0.
Board 27 x 37 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
sensing cell and the interface board are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 37.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -15.5, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.cyl("ozone_cell", 7.0, 9.0, 0.0, 6.0, BT, P["steel"], 32)
kit.box("interface_board", 22.0, 14.0, 1.0, 0.0, 2.0, BT, P["pcb"], 0.2)
kit.part_anchor("cell", 0.0, 6.0, 10.6)
kit.part_anchor("board", 0.0, 2.0, 2.8)
kit.export()
