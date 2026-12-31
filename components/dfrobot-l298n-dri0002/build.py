"""DFRobot DRI0002 L298N motor controller board v1.3. Units: mm. Board 47 x 53 mm from the wiki; component and terminal positions follow the wiki's board drawing, approximate."""
import kit
kit.start()
P = kit.palette()
board = kit.box("pcb", 47.0, 53.0, 1.6, 0, 0, 0, kit.mat("pcb_k", (0.02, 0.02, 0.025), 0, .5))
for x, y in ((-20.0, -22.0), (20.0, -22.0), (-20.0, 22.0), (20.0, 22.0)):
    kit.drill(board, 1.6, x, y)
kit.box("l298", 15.0, 6.0, 12.0, 0, 20.0, 1.6, P["ic"], 0.3)
kit.box("heatsink", 17.0, 4.0, 14.0, 0, 20.0, 13.6, P["steel"], 0.3)
kit.part_anchor("l298", 0, 20.0, 28.0)
kit.part_anchor("motor_a", -17.0, 3.0, 9.0)
kit.part_anchor("motor_b", 17.0, 3.0, 9.0)
green = kit.mat("term_green", (0.1, 0.65, 0.2), 0, .5)
blue = kit.mat("term_blue", (0.1, 0.3, 0.8), 0, .5)
kit.box("m1_block", 8.0, 12.0, 9.0, -17.0, 3.0, 1.6, green, 0.3)
kit.box("m2_block", 8.0, 12.0, 9.0, 17.0, 3.0, 1.6, green, 0.3)
kit.pin_anchor("M1_PLUS", -17.0, 7.0, 11.0)
kit.pin_anchor("M1_MINUS", -17.0, -1.0, 11.0)
kit.pin_anchor("M2_PLUS", 17.0, -1.0, 11.0)
kit.pin_anchor("M2_MINUS", 17.0, 7.0, 11.0)
kit.box("power_block", 20.0, 8.0, 9.0, 0, -15.0, 1.6, blue, 0.3)
kit.part_anchor("power", 0, -15.0, 11.5)
for nm, x in (("VD", -6.5), ("GND", 0.0), ("VS", 6.5)):
    kit.pin_anchor(nm, x, -20.0, 7.0)
for nm, x, y in (("E1", -14.0, -21.0), ("M1", -11.46, -21.0), ("E2", 11.46, -21.0), ("M2", 14.0, -21.0)):
    kit.box(f"hdr_{nm}", 0.64, 0.64, 8.0, x, y, 1.6, P["gold"], 0.05)
    kit.pin_anchor(nm, x, y - 3.0, 9.6)
kit.export()
