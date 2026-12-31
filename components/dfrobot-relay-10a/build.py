"""DFRobot Gravity digital 10 A relay module (DFR0473). Units: mm. Z up, board bottom at z=0, relay up.
Module 38 x 33 x 20 mm from the wiki (the wiki gives the total size, not the PCB size; the board here uses 38 x 33 mm).
The three-pin control row is placed by eye on the -Y edge. The relay and the screw terminal block are simple shapes
placed by eye; the wiki gives no pin names for the load terminals, so they are drawn without pins."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(38.0, 33.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'CTL'], -2.54, -14.5, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'CTL': 'D'})
kit.box("relay_body", 20.0, 15.0, 16.0, 0.0, 2.0, BT, P["ic"], 0.3)
kit.box("terminal_block", 24.0, 8.0, 9.0, 0.0, 12.0, BT, P["plastic"], 0.3)
kit.part_anchor("relay", 0.0, 2.0, 18.6)
kit.part_anchor("terminals", 0.0, 12.0, 10.6)
kit.export()
