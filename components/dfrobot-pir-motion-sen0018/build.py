"""DFRobot Gravity digital infrared motion sensor (SEN0018). Units: mm. Z up, housing bottom at z=0, lens facing up.
Board 28 x 36 mm from the wiki. The lens dome, sensing can, trigger jumper and latency potentiometer are simple
shapes placed by eye. The three pins are placed by eye on the front edge."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 28.0, 36.0, BT, 0, 0, 0, kit.mat("pcb_pir", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.cyl("sensor_can", 5.5, 7.0, 0.0, -4.0, BT, P["steel"], 24)
kit.cyl("lens_dome", 10.0, 6.0, 0.0, 4.0, BT, P["white"], 40)
kit.box("trigger_jumper", 2.5, 5.0, 3.0, -8.0, -12.0, BT, P["plastic"], 0.2)
kit.cyl("latency_pot", 2.6, 3.5, 8.0, -12.0, BT, P["ceramic"], 20)
fam.chip_text("PIR", 1.2, 0.0, -4.0, BT + 7.1)
kit.cyl("post_OUT", 0.32, 5.0, -2.54, -15.0, 0.0, P["tin"], 10)
kit.pin_anchor("OUT", -2.54, -15.0, 5.5)
kit.cyl("post_VCC", 0.32, 5.0, 0.0, -15.0, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", 0.0, -15.0, 5.5)
kit.cyl("post_GND", 0.32, 5.0, 2.54, -15.0, 0.0, P["tin"], 10)
kit.pin_anchor("GND", 2.54, -15.0, 5.5)
kit.part_anchor("lens", 0.0, 4.0, 7.6)
kit.part_anchor("sensor", 0.0, -4.0, 8.6)
kit.part_anchor("jumper", -8.0, -12.0, 4.6)
kit.part_anchor("pot", 8.0, -12.0, 5.1)
kit.export()
