"""DFRobot Gravity analog signal isolation module (DFR0504). Units: mm. Z up, board bottom at z=0, chips up.
Module 42 x 32 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered order: pins 1
to 3 on the MCU side, pins 4 and 5 on the sensor side. The isolation barrier chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['AOUT', 'VCC', 'GND', 'ISO_GND', 'ISO_VCC'], -5.08, -13.0, BT, direction='x', label_side=1, label_text={'AOUT': 'A', 'VCC': '+', 'GND': '-', 'ISO_GND': 'A', 'ISO_VCC': '-'})
kit.box("isolator_ic", 6.0, 6.0, 1.0, -8.0, 4.0, BT, P["ic"], 0.1)
kit.box("barrier_ic", 6.0, 6.0, 1.0, 8.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("mcu_side", -8.0, 4.0, 2.7)
kit.part_anchor("sensor_side", 8.0, 4.0, 2.7)
kit.export()
