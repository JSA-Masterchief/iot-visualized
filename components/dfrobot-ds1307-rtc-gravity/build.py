"""DFRobot Gravity I2C DS1307 real-time clock module (DFR0151). Units: mm. Z up, board bottom at z=0.
Board 22 x 27 mm from the wiki's specification table. The five-pin header is on the -Y edge in the wiki's numbered
order: 1 VCC (5V), 2 GND, 3 SCL, 4 SDA, 5 SQ. The wiki's second connector (XH2.54, pins 6 to 9) repeats the same
signals and is not drawn. The clock chip and the battery holder are blocks placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'SQ'], -5.08, -10.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'SQ': 'SQ'})
kit.box("rtc_ic", 5.0, 5.0, 1.2, 0.0, 3.0, BT, P["ic"], 0.1)
kit.box("coin_cell_holder", 9.0, 9.0, 3.0, 0.0, -3.0, BT, P["steel"], 0.4)
kit.part_anchor("rtc_chip", 0.0, 3.0, 2.8)
kit.part_anchor("coin_cell_holder", 0.0, -3.0, 4.6)
kit.export()
