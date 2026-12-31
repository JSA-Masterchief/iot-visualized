"""DFRobot Gravity digital self-locking switch (DFR0423). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki. The three-pin header is on the -Y edge in the wiki's order from its pinout image:
1 GND, 2 VCC, 3 DIGITAL. The red push button and the indicator LEDs are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'DO'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'DO': 'DIGITAL'})
kit.cyl("push_button", 4.0, 3.0, 0.0, 1.0, BT, P["red"], 24)
kit.box("latch_ic", 4.0, 4.0, 1.0, 9.0, 3.0, BT, P["ic"], 0.1)
kit.cyl("indicator_led", 1.0, 0.8, -8.0, 4.0, BT, P["red"], 16)
kit.part_anchor("switch", 0.0, 1.0, 4.6)
kit.part_anchor("latch_ic", 9.0, 3.0, 2.6)
kit.part_anchor("indicator_led", -8.0, 4.0, 2.6)
kit.export()
