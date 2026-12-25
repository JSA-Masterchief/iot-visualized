"""DFRobot Gravity IR thermometer with the MLX90614 sensor (SEN0206). Units: mm. Z up, board bottom at z=0, sensor facing up.
Board 31.5 x 18 mm from the wiki. The four-pin header is placed by eye on the -Y edge. The round sensor can and the
window are simple shapes placed by eye; the wiki gives no drawing with their positions."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(31.5, 18.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -7.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.cyl("ir_can", 4.0, 4.0, 0.0, 1.0, BT, P["steel"], 24)
kit.cyl("ir_window", 3.0, 0.8, 0.0, 1.0, BT + 4.0, P["crystal"], 24)
fam.chip_text("MLX90614", 0.7, 0.0, -4.5, BT + 0.05)
kit.part_anchor("ir_sensor", 0.0, 1.0, 3.6)
kit.part_anchor("lens", 0.0, 1.0, 6.4)
kit.export()
