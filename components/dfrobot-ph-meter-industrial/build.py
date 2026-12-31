"""DFRobot Gravity industrial pH meter kit, signal board (SEN0169). Units: mm. Z up, board bottom at z=0, chips up.
Signal board 43 x 32 mm from the wiki. The three-pin header is placed by eye on the -Y edge in the wiki's numbered order.
The BNC socket for the probe, the gain potentiometer and the power LED are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(43.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'ANA'], -2.54, -13.0, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'ANA': 'A'})
kit.cyl("bnc_socket", 4.0, 6.0, 14.0, 8.0, BT, P["steel"], 24)
kit.cyl("gain_pot", 2.5, 2.0, -8.0, 4.0, BT, P["steel"], 24)
kit.cyl("power_led", 1.2, 0.8, -12.0, 9.0, BT, P["green"], 16)
kit.box("signal_ic", 7.0, 7.0, 1.0, -2.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("signal", -2.0, 4.0, 2.7)
kit.part_anchor("probe_socket", 14.0, 8.0, 7.6)
kit.part_anchor("gain_pot", 0, 0, 4.0)
kit.part_anchor("power_led", 0, 0, 4.0)
kit.export()
