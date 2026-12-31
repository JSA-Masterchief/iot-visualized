"""DFRobot Gravity I2C RGB colourful button module (DFR0991). Units: mm. Z up, board bottom at z=0.
Board 37 x 32 mm from the wiki. The five-pin header is placed by eye on the -Y edge in the wiki's table order:
D (SDA), C (SCL), + (VCC), - (GND), INT (interrupt)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'VCC', 'GND', 'INT'], -5.08, -12.0, BT, direction='x', label_side=1, label_text={'SDA': 'D', 'SCL': 'C', 'VCC': '+', 'GND': '-', 'INT': 'INT'})
kit.cyl("push_button", 6.0, 3.0, 0.0, 3.0, BT, P["red"], 28)
kit.box("rgb_led", 4.0, 4.0, 1.0, -10.0, 8.0, BT, P["white"], 0.2)
kit.box("driver_ic", 4.0, 4.0, 1.0, 10.0, 8.0, BT, P["ic"], 0.1)
kit.part_anchor("button", 0.0, 3.0, 4.6)
kit.part_anchor("rgb_led", -10.0, 8.0, 2.6)
kit.export()
