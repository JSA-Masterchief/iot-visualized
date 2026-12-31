"""Joy-IT KY-012 active piezo buzzer module (COM-KY012APB). Units: mm. Z up, board bottom at z=0.
Board 15 x 25 mm is from the datasheet (height 12 mm). Three-pin header S, middle, - as printed on the board in the manual picture.
The buzzer can is a simple cylinder."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.0, 25.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'MID', 'GND'], -2.54, -9.90, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'MID': '', 'GND': '-'})
kit.cyl("buzzer_can", 5.5, 10.4, 0.0, 3.0, BT, P["ic"], 32)
kit.part_anchor("piezo_buzzer", 0.0, 3.0, 12.0)
kit.export()
