"""DFRobot Gravity digital pyroelectric infrared (PIR) motion sensor (SEN0171). Units: mm. Z up, board bottom at z=0.
Module 30 x 22 mm from the wiki's specification table. The three-pin PH2.0 header is on the -Y edge in the wiki's
pinout-image order: D (output), + (power), - (ground). The pyroelectric sensor is a dome placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'VCC', 'GND'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'VCC': '+', 'GND': '-'})
kit.box("pir_ic", 5.0, 5.0, 1.2, -6.0, 2.0, BT, P["ic"], 0.1)
kit.box("fresnel_dome", 10.0, 9.0, 6.0, 9.0, 2.0, BT, P["white"], 1.5)
kit.part_anchor("pir_chip", -6.0, 2.0, 2.8)
kit.part_anchor("fresnel_dome", 9.0, 2.0, 7.6)
kit.export()
