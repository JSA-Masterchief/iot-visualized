"""DFRobot Gravity I2C SD2405AL real-time clock module (DFR0469). Units: mm. Z up, board bottom at z=0.
Board 35.5 x 22 mm from the wiki's specification table. The five-pin XH2.54 header is on the -Y edge in the wiki's
order: SDA, SCL, GND, VCC, INT. The Gravity connector repeats the four signals and is not drawn. The clock chip is a block."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(35.5, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC', 'INT'], -5.08, -8.0, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC', 'INT': 'INT'})
kit.box("rtc_ic", 5.0, 5.0, 1.2, 4.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("rtc_chip", 4.0, 2.0, 2.8)
kit.export()
