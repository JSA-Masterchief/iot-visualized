"""Joy-IT SEN-BME680 4-in-1 air quality sensor board. Units: mm. Z up, board bottom at z=0.
The manual gives no board size, so the 20 x 18 mm outline is placed by eye. The six-pin header VCC, GND, SCL, SDA, SD0, CS is the order of the
labels in the manual's SPI table and picture."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 18.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'SD0', 'CS'], -6.35, -6.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'SD0': 'SD0', 'CS': 'CS'})
kit.box("bme680_can", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["tin"], 0.05)
kit.part_anchor("bme680_chip", 0.0, 2.0, 2.6)
kit.export()
