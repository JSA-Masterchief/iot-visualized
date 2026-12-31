"""DFRobot Gravity digital water flow sensor, 1/2 inch (SEN0217). Units: mm. Z up, housing bottom at z=0, pipe along X.
Housing 62 x 36 x 35 mm from the wiki (the wiki gives the total dimension). The fittings are cylinders and the three
wire posts are placed by eye on the front face."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("housing", 62.0, 36.0, 35.0, 0.0, 0.0, 0.0, P["white"], 1.0)
kit.cyl("fitting_left", 10.0, 12.0, -36.0, 0.0, 17.5, P["plastic"], 32, axis="X")
kit.cyl("fitting_right", 10.0, 12.0, 36.0, 0.0, 17.5, P["plastic"], 32, axis="X")
kit.box("lead_block", 9.0, 4.0, 4.0, 0.0, 18.0, 6.0, P["plastic"], 0.3)
kit.cyl("post_SIG", 0.32, 5.0, -2.54, 19.0, 0.0, P["tin"], 10)
kit.pin_anchor("SIG", -2.54, 19.0, 5.5)
kit.cyl("post_VCC", 0.32, 5.0, 0.0, 19.0, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", 0.0, 19.0, 5.5)
kit.cyl("post_GND", 0.32, 5.0, 2.54, 19.0, 0.0, P["tin"], 10)
kit.pin_anchor("GND", 2.54, 19.0, 5.5)
kit.part_anchor("body", 0.0, 0.0, 35.0)
kit.part_anchor("flow_element", 0.0, 0.0, 16.0)
kit.part_anchor("connector", 0.0, 18.0, 8.0)
kit.export()
