"""DFRobot Fermion DS3231 precision RTC breakout (DFR0819). Units: mm. Z up, board bottom at z=0.
Board 22.5 x 21 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND,
3 SCL, 4 SDA, 5 INT, 6 RST. The clock chip and the crystal are blocks placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.5, 21.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT', 'RST'], -6.35, -8.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'INT': 'INT', 'RST': 'RST'})
kit.box("rtc_ic", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("crystal", 1.5, 0.8, 6.5, -4.0, BT, P["crystal"], 16)
kit.part_anchor("rtc_chip", 0.0, 2.0, 2.8)
kit.part_anchor("crystal", 6.5, -4.0, 2.4000000000000004)
kit.export()
