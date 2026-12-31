"""Joy-IT SEN-IR-TEMP infrared thermometer module (MLX90614). Units: mm. Z up, board bottom at z=0.
Board 24 x 12 mm and height 8 mm are from the datasheet. Pin order VIN, GND, SCL, SDA is the manual's Arduino wiring table. The sensor can
is a simple cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(24.0, 12.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VIN', 'GND', 'SCL', 'SDA'], -3.81, -3.40, BT, direction='x', label_side=1, label_text={'VIN': 'VIN', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.cyl("mlx_can", 4.2, 5.0, 4.0, 1.5, BT, P["tin"], 24)
kit.part_anchor("ir_sensor", 4.0, 1.5, 6.6)
kit.export()
