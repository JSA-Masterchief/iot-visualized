"""DFRobot Gravity bright LED module (DFR0438). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki. The three-pin header is on the -Y edge in the wiki's pinout-image order: 1 Signal,
2 Vcc, 3 GND. The high-power LED and its series driver are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': '+', 'GND': '-'})
kit.box("driver_fet", 3.0, 3.0, 1.2, -4.0, 0.0, BT, P["ic"], 0.1)
kit.cyl("bright_led", 2.5, 3.0, 6.0, 0.0, BT, P["white"], 24)
kit.part_anchor("bright_led", 6.0, 0.0, 4.6)
kit.part_anchor("driver_fet", -4.0, 0.0, 2.8)
kit.export()
