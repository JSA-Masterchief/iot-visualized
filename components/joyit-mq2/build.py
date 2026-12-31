"""Joy-IT SEN-MQ2 gas sensor module. Units: mm. Z up, board bottom at z=0.
Outline 51.5 x 20 mm is the datasheet size (width x length x height 17 mm). Pin order is the datasheet pin list (VCC, GND,
AOUT, DOUT). The sensor can and the blue potentiometer are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 51.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'AOUT', 'DOUT'], -3.81, -23.15, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'AOUT': 'AOUT', 'DOUT': 'DOUT'})
kit.cyl("mq_can", 7.0, 11.0, 0.0, 6.0, BT, P["tin"], 32)
kit.box("pot", 6.5, 6.5, 4.0, 0.0, -10.0, BT, P["pcb_blue"], 0.2)
kit.part_anchor("gas_sensor", 0.0, 6.0, 12.6)
kit.part_anchor("pot_threshold", 0.0, -10.0, 5.6)
kit.export()
