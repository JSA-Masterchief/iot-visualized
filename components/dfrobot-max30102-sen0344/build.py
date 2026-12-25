"""DFRobot Fermion MAX30102 heart rate and blood oxygen sensor breakout (SEN0344). Units: mm. Z up, board bottom at z=0,
sensor window facing up. Board 18 x 22 mm from the wiki. The two six-pin rows are placed by eye on the long edges.
The optical window and the chip are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['V3_1', 'GND_1', 'SCL', 'SDA', 'RST', 'NC_1'], -6.35, 9.5, BT, direction='x', label_side=-1, label_text={'V3_1': '3V3', 'GND_1': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'RST': 'RST', 'NC_1': 'NC'})
fam.header_row(['V3_2', 'GND_2', 'RX', 'TX', 'INT', 'NC_2'], -6.35, -9.5, BT, direction='x', label_side=1, label_text={'V3_2': '3V3', 'GND_2': 'GND', 'RX': 'RX', 'TX': 'TX', 'INT': 'INT', 'NC_2': 'NC'})
kit.box("optical_window", 8.0, 5.0, 0.6, 0, 1.0, BT, kit.mat("glass_dark_red", (0.32, 0.04, 0.05), 0, .15, 0.9), 0.1)
kit.box("sensor_chip", 4.0, 4.0, 0.9, -4.0, -4.0, BT, P["ic"], 0.1)
fam.chip_text("MAX30102", 0.7, -4.0, -4.0, BT + 0.95)
kit.part_anchor("window", 0.0, 1.0, 2.2)
kit.part_anchor("chip", -4.0, -4.0, 2.6)
kit.export()
