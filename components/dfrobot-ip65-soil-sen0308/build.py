"""DFRobot Gravity IP65 capacitive soil moisture sensor (SEN0308). Units: mm. Z up, probe bottom at z=0, probe along X.
Probe 175 x 30 mm from the wiki. The four-pin connector block is at the -X end and is placed by eye. The probe is a
simple flat strip; the wiki gives no drawing with its outline."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("probe_strip", 150.0, 30.0, 2.0, 12.0, 0.0, 0.0, P["pcb"], 0.2)
kit.box("sensing_fingers", 140.0, 14.0, 0.2, 12.0, 0.0, 2.0, P["gold"], 0.0)
kit.box("connector_block", 12.0, 14.0, 6.0, -80.0, 0.0, 0.0, P["white"], 0.5)
kit.cyl("post_VCC", 0.32, 5.0, -84.0, -3.81, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", -84.0, -3.81, 5.5)
kit.cyl("post_GND_1", 0.32, 5.0, -84.0, -1.27, 0.0, P["tin"], 10)
kit.pin_anchor("GND_1", -84.0, -1.27, 5.5)
kit.cyl("post_SIG", 0.32, 5.0, -84.0, 1.27, 0.0, P["tin"], 10)
kit.pin_anchor("SIG", -84.0, 1.27, 5.5)
kit.cyl("post_GND_2", 0.32, 5.0, -84.0, 3.81, 0.0, P["tin"], 10)
kit.pin_anchor("GND_2", -84.0, 3.81, 5.5)
kit.part_anchor("probe", 12.0, 0.0, 3.0)
kit.part_anchor("connector", -80.0, 0.0, 8.0)
kit.export()
