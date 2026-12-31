"""DFRobot Fermion MCP9808 high-accuracy I2C temperature sensor (SEN0435). Units: mm. Z up, board bottom at z=0.
Board 18.5 x 23 mm from the wiki. The eight-pin header runs down the left edge in the wiki's table order:
VCC, GND, SCL, SDA, ALT, A0, A1, A2. The sensor chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.5, 23.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'ALT', 'A0', 'A1', 'A2'], -6.0, 8.5, BT, direction='y', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'ALT': 'ALT', 'A0': 'A0', 'A1': 'A1', 'A2': 'A2'})
kit.box("mcp9808_ic", 4.0, 4.0, 1.2, 2.5, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("temp_sensor", 2.5, 2.0, 2.8)
kit.export()
