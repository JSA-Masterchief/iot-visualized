"""DFRobot Gravity BME280 temperature, humidity and pressure sensor (SEN0236). Units: mm. Z up, board bottom at z=0.
Board 22 x 25 mm from the wiki. The four-pin header is placed by eye on the bottom edge. The sensor chip is a box
with a metal lid placed by eye; the wiki gives no drawing with its position."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 25.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -9.5, BT, direction='x', label_side=-1, label_text={})
kit.box("bme_chip", 3.0, 3.0, 1.0, 0.0, 3.0, BT, P["steel"], 0.1)
kit.box("bme_cap", 2.0, 2.0, 0.6, 0.0, 6.0, BT, P["ic"], 0.05)
kit.box("pullup_r", 2.0, 1.0, 0.6, -5.0, -3.0, BT, P["ceramic"], 0.05)
fam.chip_text("BME280", 0.9, 0.0, 0.5, BT + 0.02)
kit.part_anchor("sensor", 0.0, 3.0, 3.6)
kit.part_anchor("connector", -3.81, -9.5, 4.6)
kit.export()
