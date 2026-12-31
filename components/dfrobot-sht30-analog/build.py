"""DFRobot Gravity analog SHT30 temperature and humidity sensor (DFR0588). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 32 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
SHT30 chip is a simple box, with a vent shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'RH', 'T'], -3.81, -13.5, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'RH': 'RH', 'T': 'T'})
kit.box("sht30_chip", 3.0, 3.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.box("vent", 6.0, 4.0, 1.0, 0.0, 10.0, BT, P["mesh"], 0.1)
kit.part_anchor("sensor", 0.0, 4.0, 2.8)
kit.part_anchor("vent", 0, 0, 4.0)
kit.export()
