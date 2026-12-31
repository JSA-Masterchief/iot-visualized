"""DFRobot Gravity I2C 3.7 V lithium battery fuel gauge (DFR0563). Units: mm. Z up, board bottom at z=0, chip up.
Board 22 x 30 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's list order. The fuel
gauge chip and the battery connector are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'ALR', 'BATIN'], -6.35, -13.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D', 'ALR': 'ALR', 'BATIN': 'BAT IN'})
kit.box("gauge_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.box("battery_pad", 8.0, 4.0, 1.0, 0.0, 10.0, BT, P["tin"], 0.1)
kit.part_anchor("gauge", 0.0, 4.0, 2.7)
kit.part_anchor("battery", 0.0, 10.0, 2.7)
kit.export()
