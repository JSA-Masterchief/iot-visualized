"""DFRobot Gravity laser PM2.5 air quality sensor (SEN0177). Units: mm. Z up, housing bottom at z=0, inlet on top.
Housing 65 x 42 x 23 mm from the wiki (the sensor datasheet gives 46 x 35 x 20 mm; the wiki size is used). The eight-pin
row is placed by eye on the front face. The inlet and fan grille are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("housing", 65.0, 42.0, 23.0, 0.0, 0.0, 0.0, P["ic"], 1.0)   # W9: the sensor is black in the photo
kit.cyl("fan_port", 8.5, 0.4, 20.0, 0.0, 23.0, P["mesh"], 40)
kit.box("front_connector", 22.0, 4.0, 4.0, 0.0, -23.0, 9.0, P["plastic"], 0.3)
kit.cyl("inlet", 6.0, 3.0, 0.0, 0.0, 23.0, P["plastic"], 32)
kit.cyl("grille", 5.0, 0.6, 0.0, 0.0, 26.0, P["mesh"], 32)
kit.box("label", 30.0, 0.2, 10.0, -8.0, 21.0, 5.0, P["silk"], 0.0)
kit.cyl("post_VCC", 0.32, 5.0, -8.89, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", -8.89, -26.0, 5.5)
kit.cyl("post_GND", 0.32, 5.0, -6.35, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("GND", -6.35, -26.0, 5.5)
kit.cyl("post_SET", 0.32, 5.0, -3.81, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("SET", -3.81, -26.0, 5.5)
kit.cyl("post_RXD", 0.32, 5.0, -1.27, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("RXD", -1.27, -26.0, 5.5)
kit.cyl("post_TXD", 0.32, 5.0, 1.27, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("TXD", 1.27, -26.0, 5.5)
kit.cyl("post_RESET", 0.32, 5.0, 3.81, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("RESET", 3.81, -26.0, 5.5)
kit.cyl("post_NC_1", 0.32, 5.0, 6.35, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("NC_1", 6.35, -26.0, 5.5)
kit.cyl("post_NC_2", 0.32, 5.0, 8.89, -26.0, 0.0, P["tin"], 10)
kit.pin_anchor("NC_2", 8.89, -26.0, 5.5)
kit.part_anchor("sensor", 0.0, 0.0, 12.0)
kit.part_anchor("laser", -10.0, 0.0, 6.0)
kit.part_anchor("connector", 0.0, -23.0, 13.0)
kit.export()
