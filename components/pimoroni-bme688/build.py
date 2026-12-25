"""Pimoroni BME688 4-in-1 air quality breakout (PIM575). Units: mm. Z up, board bottom at z=0, sensor side up.
Top view: +Y is the top of the board, the 5-pad header is on the bottom edge.
Outline, mounting holes (2.7 mm from the top and sides, about 2.5 mm across), header pad row (2.54 mm pitch, 1.5 mm
from the bottom edge) and the 19 x 19 mm size all come from BME688_mechanical_drawing.png. The sensor package is
drawn at the position in that drawing. The Qwiic connector, the LDO and the level shifter are simplified boxes placed
from the same drawing; their sizes are approximate. The drawing's header labels (5, 4, 3) and the schematic's J2
pin names give the pad order."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
pcb = kit.outline_board("pcb", [(-9.5, 9.5), (9.5, 9.5), (9.5, -3.5), (7.6, -3.5), (7.6, -9.5), (-7.6, -9.5), (-7.6, -3.5), (-9.5, -3.5)], BT, kit.mat("pcb_bme688", (0.02, 0.02, 0.025), 0, .5))
for (x, y) in [(-6.8, 6.8), (6.8, 6.8)]:
    kit.drill(pcb, 1.3, x, y)
    kit.torus("hole_ring", 1.65, 0.16, x, y, BT, P["tin"])
kit.box("sensor_body", 3.0, 3.0, 0.9, 0.0, 6.5, BT, kit.mat("bme688_can", (0.08, 0.08, 0.09), 0.2, .4), 0.1)
kit.box("qwiic", 4.35, 5.9, 2.5, -7.0, 0.4, BT, P["white"], 0.2)
kit.box("ldo", 2.0, 2.0, 0.9, -2.0, -1.0, BT, P["ic"], 0.1)
kit.box("level_shifter", 2.0, 1.4, 0.9, 4.7, -1.5, BT, P["ic"], 0.1)
kit.cyl("pad", 0.6, 0.04, -5.08, -8.0, BT, P["gold"], 20)
kit.pin_anchor("5V", -5.08, -8.0, BT + 0.8)
kit.cyl("pad", 0.6, 0.04, -2.54, -8.0, BT, P["gold"], 20)
kit.pin_anchor("SDA", -2.54, -8.0, BT + 0.8)
kit.cyl("pad", 0.6, 0.04, 0.0, -8.0, BT, P["gold"], 20)
kit.pin_anchor("SCL", 0.0, -8.0, BT + 0.8)
kit.cyl("pad", 0.6, 0.04, 2.54, -8.0, BT, P["gold"], 20)
kit.pin_anchor("NC2", 2.54, -8.0, BT + 0.8)
kit.cyl("pad", 0.6, 0.04, 5.08, -8.0, BT, P["gold"], 20)
kit.pin_anchor("GND", 5.08, -8.0, BT + 0.8)
kit.part_anchor("chip", 0.0, 6.5, BT + 1.5)
kit.part_anchor("qwiic", -7.0, 0.4, BT + 1.5)
kit.part_anchor("regulator", -2.0, -1.0, BT + 1.0)
kit.part_anchor("level_shifter", 4.7, -1.5, BT + 1.0)
kit.export()
