"""DFRobot Gravity liquid flow sensor G1/2 (SEN0550). Units: mm. Z up, board bottom at z=0.
The wiki gives three wire colours and no board size, so the 30 x 20 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: green OUT, red VCC, black GND. The G1/2 pipe fitting (20.5 mm outer diameter, 29 mm long per the wiki) is shown by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['OUT', 'VCC', 'GND'], -2.54, -7.5, BT, direction='x', label_side=1, label_text={'OUT': 'OUT', 'VCC': 'VCC', 'GND': 'GND'})
kit.cyl("pipe_fitting", 8.0, 20.0, 0.0, 0.0, BT, P["steel"], 32)
kit.box("flow_pcb", 14.0, 10.0, 1.0, 0.0, -14.0, BT, P["ic"], 0.1)
kit.part_anchor("pipe_fitting", 0.0, 0.0, 11.6)
kit.part_anchor("flow_pcb", 0.0, -14.0, 2.6)
kit.export()
