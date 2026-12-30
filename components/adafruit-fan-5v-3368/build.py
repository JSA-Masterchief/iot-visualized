"""Adafruit 3368 miniature fan. Units: mm. 30 x 30 x 8 mm, 80 mm wire from the page; blades and screw holes approximate."""
import kit
kit.start()
P = kit.palette()
blk = kit.mat("fan_black", (0.03, 0.03, 0.035), 0, .5)
kit.box("frame", 30.0, 30.0, 8.0, 0, 0, 0, blk, 1.0)
kit.cyl("hub", 6.0, 8.5, 0, 0, 0, P["steel"], 32)
for k in range(7):
    kit.box("blade", 10.0, 2.5, 0.8, 0, 0, 3.0, blk).rotation_euler[2] = k * 0.8976
kit.part_anchor("rotor", 0, 0, 9.0)
kit.part_anchor("frame", 14.0, 14.0, 8.5)
kit.cyl("wire_VCC", 0.6, 30.0, 30.0, -1.27, 4.0, kit.mat("w_r", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
kit.cyl("wire_GND", 0.6, 30.0, 30.0, 1.27, 4.0, kit.mat("w_k", (0.05, 0.05, 0.05), 0, .5), 12, axis="X")
kit.pin_anchor("VCC", 46.0, -1.27, 4.0)
kit.pin_anchor("GND", 46.0, 1.27, 4.0)
kit.export()
