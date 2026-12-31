"""DFRobot Gravity UV index sensor (SEN0636). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki's dimensions. Four pins on the -Y edge in the wiki's numbered order: 1 D/R (SDA or UART RXD), 2 C/T (SCL or UART TXD), 3 GND, 4 VCC (3.3~5V). The wiki's fifth row is the communication mode switch, which is on the board, not a header pin. The UV sensor chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D_R', 'C_T', 'GND', 'VCC'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'D_R': 'D/R', 'C_T': 'C/T', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("uv_chip", 4.0, 4.0, 1.0, -6.0, 5.0, BT, P["ic"], 0.1)
kit.box("uv_window", 6.0, 6.0, 0.6, -6.0, 5.0, BT + 1.0, P["plastic"], 0.1)
kit.box("mode_switch", 4.0, 3.0, 2.0, 7.0, 5.0, BT, P["plastic"], 0.2)
kit.part_anchor("uv_chip", -6.0, 5.0, 2.6)
kit.part_anchor("uv_window", -6.0, 5.0, 3.2)
kit.part_anchor("mode_switch", 7.0, 5.0, 3.6)
kit.export()
