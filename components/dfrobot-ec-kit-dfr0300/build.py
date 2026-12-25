"""DFRobot lab-grade analog EC sensor kit, signal board (DFR0300). Units: mm. Z up, board bottom at z=0, chips up.
Signal board 42 x 32 mm from the wiki. The three-pin header is placed by eye on the -Y edge. The BNC socket for the
probe and the signal chip are simple shapes placed by eye; the wiki gives no drawing with their positions."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['NEG', 'POS', 'AOUT'], -2.54, -13.0, BT, direction='x', label_side=1, label_text={'NEG': '-', 'POS': '+', 'AOUT': 'A'})
kit.box("signal_ic", 8.0, 8.0, 1.2, -8.0, 4.0, BT, P["ic"], 0.1)
fam.chip_text("EC", 1.1, -8.0, 4.0, BT + 1.25)
kit.cyl("bnc_socket", 4.0, 6.0, 12.0, 9.0, BT, P["steel"], 24)
kit.part_anchor("signal", -8.0, 4.0, 3.2)
kit.part_anchor("bnc", 12.0, 9.0, 7.6)
kit.export()
