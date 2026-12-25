"""DFRobot Gravity electrochemical oxygen sensor (SEN0322). Units: mm. Z up, housing bottom at z=0, sensing cell on top.
Housing 37 x 27 x 24.5 mm from the wiki. The four-pin row is placed by eye on the front face. The sensing cell and the
interface board are simple shapes placed by eye; the wiki gives no drawing with their positions."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("housing", 37.0, 27.0, 24.5, 0.0, 0.0, 0.0, P["white"], 1.0)
kit.cyl("sensing_cell", 9.0, 8.0, 0.0, 0.0, 24.5, P["steel"], 32)
kit.box("interface_board", 30.0, 20.0, 1.0, 0.0, 0.0, 8.0, P["pcb"], 0.2)
kit.box("front_strip", 14.0, 3.0, 4.0, 0.0, -14.5, 3.0, P["plastic"], 0.3)
kit.cyl("post_SDA", 0.32, 5.0, -3.81, -16.0, 0.0, P["tin"], 10)
kit.pin_anchor("SDA", -3.81, -16.0, 5.5)
kit.cyl("post_SCL", 0.32, 5.0, -1.27, -16.0, 0.0, P["tin"], 10)
kit.pin_anchor("SCL", -1.27, -16.0, 5.5)
kit.cyl("post_GND", 0.32, 5.0, 1.27, -16.0, 0.0, P["tin"], 10)
kit.pin_anchor("GND", 1.27, -16.0, 5.5)
kit.cyl("post_VCC", 0.32, 5.0, 3.81, -16.0, 0.0, P["tin"], 10)
kit.pin_anchor("VCC", 3.81, -16.0, 5.5)
kit.part_anchor("cell", 0.0, 0.0, 33.0)
kit.part_anchor("board", 0.0, 0.0, 9.5)
kit.part_anchor("connector", 0.0, -14.5, 6.0)
kit.export()
