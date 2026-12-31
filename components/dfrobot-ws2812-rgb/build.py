"""DFRobot Gravity digital WS2812 RGB LED module (DFR0605). Units: mm. Z up, board bottom at z=0, LED up.
Module 30 x 22 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
RGB LED package is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'DI', 'DO'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'DI': 'DI', 'DO': 'DO'})
kit.box("led_package", 5.0, 5.0, 1.6, 0.0, 2.0, BT, P["white"], 0.2)
kit.part_anchor("led", 0.0, 2.0, 3.6)
kit.export()
