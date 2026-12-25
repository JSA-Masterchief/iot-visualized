"""DFRobot Gravity digital water flow sensor, 1/8 inch (SEN0216). Units: mm. Z up, housing bottom at z=0, pipe along X.
Overall length 58 mm and body 35 x 26 mm from the wiki. The housing is a box, the pipe fittings are cylinders and the
three-wire lead is placed by eye. The flow element inside the housing is not visible and is shown only as an anchor."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.cyl("turbine_housing", 13.0, 26.0, 0.0, 0.0, 0.0, P["white"], 48)   # W9: round turbine body
kit.box("channel", 36.0, 13.0, 13.0, 0.0, 0.0, 6.5, P["white"], 1.0)
kit.cyl("lead", 1.8, 12.0, 0.0, 0.0, 26.0, P["ic"], 16)
kit.cyl("fitting_left", 3.5, 11.0, -23.5, 0.0, 13.0, P["plastic"], 24, axis="X")
kit.cyl("fitting_right", 3.5, 11.0, 23.5, 0.0, 13.0, P["plastic"], 24, axis="X")
kit.box("lead_block", 8.0, 4.0, 4.0, 0.0, 14.0, 4.0, P["plastic"], 0.3)
kit.cyl("post_SIG", 0.32, 5.0, -2.54, 16.0, 0.0, P["tin"], 10)
kit.pin_anchor("SIG", -2.54, 16.0, 5.5)
kit.cyl("post_VCC", 0.32, 5.0, 0.0, 16.0, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", 0.0, 16.0, 5.5)
kit.cyl("post_GND", 0.32, 5.0, 2.54, 16.0, 0.0, P["tin"], 10)
kit.pin_anchor("GND", 2.54, 16.0, 5.5)
kit.part_anchor("body", 0.0, 0.0, 30.0)
kit.part_anchor("flow_element", 0.0, 0.0, 13.0)
kit.part_anchor("connector", 0.0, 14.0, 6.0)
kit.export()
