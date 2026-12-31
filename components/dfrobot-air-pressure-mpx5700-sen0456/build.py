"""DFRobot Gravity air pressure sensor MPX5700AP (SEN0456). Units: mm. Z up, board bottom at z=0.
Board 32 x 43 mm from the wiki's circuit board size. Four pins on the -Y edge in the wiki's numbered order: 1 D (SDA), 2 C (SCL), 3 - (GND), 4 + (Vcc). The pressure port and chip are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 43.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'C', 'GND', 'VCC'], -3.81, -19.0, BT, direction='x', label_side=1, label_text={'D': 'D', 'C': 'C', 'GND': '-', 'VCC': '+'})
kit.cyl("pressure_port", 3.5, 10.0, 0.0, -10.0, BT, P["steel"], 24)
kit.box("mpx_chip", 6.0, 6.0, 2.0, 0.0, 8.0, BT, P["ic"], 0.2)
kit.part_anchor("mpx_chip", 0.0, 8.0, 3.6)
kit.export()
