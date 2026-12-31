"""Waveshare Hall Sensor. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Board size from the wiki; the sensor body is a box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 15.5, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.0)
fam.header_row(['VCC', 'GND', 'AOUT', 'DOUT'], -3.81, -5.25, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'AOUT': 'AOUT', 'DOUT': 'DOUT'})
kit.box("sensor", 8.0, 6.0, 1.5, 0.0, 2.0, BT, kit.mat("sensor_body", (0.05, 0.05, 0.06), 0, .4), 0.1)
kit.part_anchor("sensor", 0.0, 2.0, BT + 2.0)
kit.export()
