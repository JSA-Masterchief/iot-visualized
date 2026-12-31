"""DFRobot Gravity conductivity sensor switch (SEN0223). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 22 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
two external-resistor pins and the alligator-clip leads are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND', 'RP', 'RM'], -5.08, -8.5, BT, direction='x', label_side=1, label_text={'SIG': 'Signal', 'VCC': 'VCC', 'GND': 'GND', 'RP': 'R+', 'RM': 'R-'})
kit.box("switch_ic", 4.0, 4.0, 1.0, -4.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("clip_lead", 1.0, 6.0, 8.0, 4.0, BT, P["steel"], 16)
kit.part_anchor("switch", -4.0, 2.0, 2.7)
kit.part_anchor("probe_leads", 8.0, 4.0, 3.1)
kit.export()
