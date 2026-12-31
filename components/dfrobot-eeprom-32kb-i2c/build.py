"""DFRobot Gravity 32 KB I2C EEPROM memory module (DFR0117). Units: mm. Z up, board bottom at z=0, chip up.
Board 30.00 x 21.05 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's list order (+, -,
C, D). The memory chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 21.05, BT, (0.02, 0.02, 0.025), holes=[(-12.0, -8.0), (12.0, 8.0)], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
kit.box("eeprom_chip", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("memory", 0.0, 2.0, 2.7)
kit.export()
