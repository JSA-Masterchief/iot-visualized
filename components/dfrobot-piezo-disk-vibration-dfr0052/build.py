"""DFRobot piezo disk vibration sensor V2 (DFR0052). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki gives no board size on the page, so this 30 x 22 mm outline is a placeholder.
The three-pin header is on the -Y edge in the wiki's pinout-image order: GND, NC (empty), Analog. The piezo disk is
a separate disk on two leads, drawn as a cylinder placed by eye, and it wires to the screw terminal."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'NC', 'AOUT'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'NC': 'NC', 'AOUT': 'Analog'})
kit.cyl("piezo_disk", 9.0, 0.6, -12.0, 0.0, BT, P["gold"], 32)
kit.box("screw_terminal", 6.0, 6.0, 4.0, 2.0, 0.0, BT, P["plastic"], 0.3)
kit.box("buffer_ic", 4.0, 4.0, 1.0, 8.0, 3.0, BT, P["ic"], 0.1)
kit.part_anchor("piezo_disk", -12.0, 0.0, 2.2)
kit.part_anchor("screw_terminal", 2.0, 0.0, 5.6)
kit.part_anchor("buffer_ic", 8.0, 3.0, 2.6)
kit.export()
