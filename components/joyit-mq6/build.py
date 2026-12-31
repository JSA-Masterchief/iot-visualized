"""Joy-IT SEN-MQ6 liquefied petroleum gas gas sensor module. Units: mm. Z up, board bottom at z=0.
Outline 32 x 20 mm and height 22 mm are the datasheet dimensions (the datasheet does not say which of the three is which; width and length are
placed by eye). Pin order is the datasheet pin list (VCC, GND, AOUT, DOUT). The sensor can and the potentiometer are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'AOUT', 'DOUT'], -3.81, -7.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'AOUT': 'AOUT', 'DOUT': 'DOUT'})
kit.cyl("mq_can", 7.0, 11.0, 0.0, 6.0, BT, P["tin"], 32)
kit.box("pot", 6.5, 6.5, 4.0, 0.0, -8.0, BT, P["pcb_blue"], 0.2)
kit.part_anchor("gas_sensor", 0.0, 6.0, 12.6)
kit.part_anchor("pot_threshold", 0.0, -8.0, 5.6)
kit.export()
