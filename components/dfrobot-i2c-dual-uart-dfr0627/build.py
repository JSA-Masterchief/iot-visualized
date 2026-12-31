"""DFRobot Gravity I2C to dual UART module (DFR0627). Units: mm. Z up, board bottom at z=0.
Board 32.5 x 27 mm from the wiki. The six-pin header is on the -Y edge in the wiki's silkscreen order: D (SDA),
C (SCL), + (positive), - (negative), T (transmit), R (receive). The UART bridge chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.5, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'VCC', 'GND', 'TX', 'RX'], -6.35, -10.5, BT, direction='x', label_side=1, label_text={'SDA': 'D', 'SCL': 'C', 'VCC': '+', 'GND': '-', 'TX': 'T', 'RX': 'R'})
kit.box("bridge_ic", 7.0, 7.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("mount_hole_spacer", 1.2, 1.0, -11.0, -4.0, BT, P["tin"], 12)
kit.part_anchor("bridge_chip", 0.0, 2.0, 2.8)
kit.export()
