"""Keyestudio 130 DC motor driving module (KS0347). Units: mm. Z up, board bottom at z=0.
The wiki gives the module size as 31.6 x 23.7 mm, so that outline is used. Header labels on the wiki photo, top to
bottom: IN+, IN-, V, G. The motor connector on the left and the driver IC are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(31.6, 23.7, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['INA', 'INB', 'VCC', 'GND'], -3.81, -9.25, BT, direction='x', label_side=1, label_text={'INA': 'IN+', 'INB': 'IN-', 'VCC': 'V', 'GND': 'G'})
kit.box("driver_ic", 6.0, 6.0, 1.5, 0.0, 4.0, BT, P["ic"], 0.1)
kit.box("motor_plug", 6.0, 6.0, 5.0, -9.0, 6.0, BT, P["white"], 0.4)
kit.part_anchor("driver_ic", 0.0, 4.0, 3.1)
kit.part_anchor("motor_plug", -9.0, 6.0, 4.1)
kit.export()
