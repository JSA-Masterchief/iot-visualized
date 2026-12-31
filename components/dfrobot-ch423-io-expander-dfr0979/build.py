"""DFRobot Gravity CH423 I2C 24-channel IO expansion (DFR0979). Units: mm. Z up, board bottom at z=0.
Board 45 x 37 mm from the wiki's dimension. Six pins on the -Y edge in the wiki's numbered order: 1 + (power), 2 - (power -), 3 C (I2C clock), 4 D (I2C data), 5 GPIO, 6 GPO. The CH423 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(45.0, 37.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'GPIO', 'GPO'], -6.35, -16.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D', 'GPIO': 'GPIO', 'GPO': 'GPO'})
kit.box("ch423_chip", 6.0, 6.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)
kit.box("led_strip", 18.0, 4.0, 1.0, 0.0, -4.0, BT, P["red"], 0.1)
kit.part_anchor("ch423_chip", 0.0, 6.0, 2.6)
kit.part_anchor("led_strip", 0.0, -4.0, 2.6)
kit.export()
