"""DFRobot Gravity capacitive fingerprint sensor (SEN0359). Units: mm. Z up, board bottom at z=0.
Adapter board 22.5 x 32 mm from the wiki's specification table. Six pins on the -Y edge in the wiki's numbered order:
1 VCC (+), 2 GND, 3 SCL, 4 SDA, 5 IRQ, 6 LED. The round sensor is a cylinder of 21 mm diameter and 5 mm high (wiki)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.5, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'IRQ', 'LED'], -6.35, -13.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'IRQ': 'IRQ', 'LED': 'LED'})
kit.cyl("fp_sensor", 10.5, 5.0, 0.0, 2.0, BT, P["steel"], 40)
kit.box("fp_ic", 4.0, 4.0, 1.2, -7.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("fp_sensor", 0.0, 2.0, 6.6)
kit.part_anchor("fp_ic", -7.0, 2.0, 2.8)
kit.export()
