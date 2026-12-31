"""Joy-IT KY-052 BMP280 pressure and temperature module (SEN-KY052). Units: mm. Z up, board bottom at z=0.
Board size 15.5 x 12 mm is from the datasheet. The six-pin header order VCC, GND, SCL, SDA, CSB, SDO is the order of the
labels in the manual's wiring pictures. The sensor can is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.5, 12.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'CSB', 'SDO'], -6.35, -3.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'CSB': 'CSB', 'SDO': 'SDO'})
kit.box("bmp280_can", 2.5, 2.0, 0.9, 0.0, 1.5, BT, P["ic"], 0.05)
kit.part_anchor("bmp280_chip", 0.0, 1.5, 2.5)
kit.export()
