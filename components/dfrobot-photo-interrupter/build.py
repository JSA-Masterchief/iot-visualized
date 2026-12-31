"""DFRobot Gravity infrared photo interrupter (DFR1129). Units: mm. Z up, board bottom at z=0.
Board 27 x 32 mm from the wiki (the wiki gives the product size 27x32mm). The three-pin header is placed by eye on the -Y
edge in the wiki's numbered order: 1 D (output), 2 VCC, 3 GND. The slot is two blocks with a 5.0 mm gap (wiki photonic gap)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'VCC', 'GND'], -2.54, -12.0, BT, direction='x', label_side=1, label_text={'D': 'D', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("slot_left", 5.0, 9.0, 4.0, -5.5, 2.0, BT, P["ic"], 0.1)
kit.box("slot_right", 5.0, 9.0, 4.0, 5.5, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("slot", 0.0, 2.0, 5.6)
kit.export()
