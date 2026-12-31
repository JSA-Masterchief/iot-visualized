"""Joy-IT SEN-HM3301 laser fine dust (PM) sensor. Units: mm. Z up, board bottom at z=0.
Size 41 x 64,5 x 17 mm is from the datasheet. The four pins GND, SCL, SDA, 5V are the order of the manual's wiring table and picture. The sensor housing is a simple
box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(41.0, 64.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'SCL', 'SDA', 'V5'], -3.81, -29.65, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'V5': '5V'})
kit.box("pm_housing", 37.0, 40.0, 14.0, 0.0, 6.0, BT, P["ic"], 0.3)
kit.part_anchor("pm_sensor", 0.0, 6.0, 15.6)
kit.export()
