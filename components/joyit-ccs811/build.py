"""Joy-IT SEN-CCS811V1 air quality sensor (CCS811 board). Units: mm. Z up, board bottom at z=0.
The manual gives no board size, so the 20 x 20 mm outline is placed by eye. Eight-pin header VIN, 3v3, GND, SDA, SCL, WAKE, RST, INT is read
from the board picture in the manual (page 3, rendered at 6x)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VIN', 'V3V3', 'GND', 'SDA', 'SCL', 'WAKE', 'RST', 'INT'], -8.89, -7.40, BT, direction='x', label_side=1, label_text={'VIN': 'VIN', 'V3V3': '3v3', 'GND': 'GND', 'SDA': 'SDA', 'SCL': 'SCL', 'WAKE': 'WAKE', 'RST': 'RST', 'INT': 'INT'})
kit.box("ccs811_chip", 4.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.05)
kit.part_anchor("ccs811_chip", 0.0, 2.0, 2.6)
kit.export()
