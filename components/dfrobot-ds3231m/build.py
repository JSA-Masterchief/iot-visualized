"""DFRobot Fermion DS3231M MEMS precise RTC module (DFR0641). Units: mm. Z up, board bottom at z=0, chip up.
Board 22.5 x 21 mm from the wiki. The seven-pin row is placed by eye on the -Y edge in the wiki's numbered order.
The RTC chip and the MEMS resonator are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.5, 21.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT', 'RST', 'K32'], -7.62, -8.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'INT': 'INT', 'RST': 'RST', 'K32': '32K'})
kit.box("rtc_chip", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("mems_resonator", 3.0, 2.0, 0.8, 5.0, 5.0, BT, P["steel"], 0.2)
kit.part_anchor("rtc", 0.0, 2.0, 3.0)
kit.part_anchor("mems_resonator", 0, 0, 4.0)
kit.export()
