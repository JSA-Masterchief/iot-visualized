"""DFRobot UART infrared CO2 sensor (SEN0220). Units: mm. Z up, board bottom at z=0.
Board 21 x 27.11 mm from the wiki's specification table. The five-pin header is on the -Y edge in the wiki's numbered
order: 1 RX, 2 TX, 3 GND, 4 VCC, 5 detector connection. The NDIR optical cell is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(21.0, 27.11, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['RX', 'TX', 'GND', 'VCC', 'DET'], -5.08, -10.5, BT, direction='x', label_side=1, label_text={'RX': 'RX', 'TX': 'TX', 'GND': 'GND', 'VCC': 'VCC', 'DET': 'DET'})
kit.cyl("optical_cell", 5.0, 9.0, 0.0, 2.0, BT, P["steel"], 28)
kit.box("driver_ic", 5.0, 5.0, 1.2, -5.0, -2.0, BT, P["ic"], 0.1)
kit.part_anchor("optical_cell", 0.0, 2.0, 10.6)
kit.part_anchor("driver_ic", -5.0, -2.0, 2.8)
kit.export()
