"""DFRobot Gravity analog water pressure sensor (SEN0257). Units: mm. Z up, body bottom at z=0, thread on -X.
The wiki gives no body size, so the cylinder below is a placeholder placed by eye, not a measured size. The G1/4 thread
and the three wire posts are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.cyl("body", 12.0, 30.0, 0.0, 0.0, 0.0, P["steel"], 40)
kit.cyl("thread", 7.0, 10.0, -20.0, 0.0, 10.0, P["steel"], 32, axis="X")
kit.box("lead_block", 9.0, 4.0, 4.0, 0.0, 0.0, 26.0, P["plastic"], 0.3)
kit.cyl("post_SIG", 0.32, 5.0, -2.54, 0.0, 0.0, P["tin"], 10)
kit.pin_anchor("SIG", -2.54, 0.0, 5.5)
kit.cyl("post_VCC", 0.32, 5.0, 0.0, 0.0, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", 0.0, 0.0, 5.5)
kit.cyl("post_GND", 0.32, 5.0, 2.54, 0.0, 0.0, P["tin"], 10)
kit.pin_anchor("GND", 2.54, 0.0, 5.5)
kit.part_anchor("sensor", 0.0, 0.0, 30.0)
kit.part_anchor("connector", 0.0, 0.0, 26.0)
kit.part_anchor("thread", 0, 0, 4.0)
kit.export()
