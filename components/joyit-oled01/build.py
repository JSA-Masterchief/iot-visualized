"""Joy-IT SBC-OLED01 0.96 inch I2C OLED display (SSD1306). Units: mm. Z up, board bottom at z=0.
Board 27.4 x 27.8 mm and height 11.2 mm are from the datasheet. Four-pin header GND, VCC, SCL, SDA is the order of the manual's wiring table.
The glass panel is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.4, 27.8, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SCL', 'SDA'], -3.81, -11.30, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("oled_panel", 24.0, 14.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("oled_panel", 0.0, 2.0, 2.8)
kit.export()
