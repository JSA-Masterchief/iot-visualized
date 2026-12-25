"""DFRobot Gravity analog ambient light sensor (DFR0026). Units: mm. Z up, board bottom at z=0, light sensor facing up.
Board 22 x 30 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The light sensor is a
cylinder placed by eye; the wiki gives no size for it."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['S', 'VCC', 'GND'], -2.54, -12.0, BT, direction='x', label_side=-1, label_text={'S': 'S', 'VCC': 'VCC', 'GND': 'GND'})
kit.cyl("light_sensor", 2.5, 1.5, 0.0, 4.0, BT, kit.mat("ldr_cell", (0.55, 0.42, 0.30), 0, .4), 24)
kit.cyl("light_lens", 2.2, 0.4, 0.0, 4.0, BT + 1.5, P["crystal"], 24)
fam.chip_text("LIGHT", 1.1, 0.0, -2.0, BT + 0.02)
kit.part_anchor("light_sensor", 0.0, 4.0, 3.6)
kit.part_anchor("connector", -2.54, -12.0, 4.6)
kit.export()
