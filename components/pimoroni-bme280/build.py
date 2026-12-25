"""Pimoroni BME280 temperature, pressure and humidity breakout (PIM472). Units: mm. Z up, board bottom at z=0.
Top view: +Y is the top of the board, the 5-pad header is on the bottom edge.
APPROXIMATE: this board has no dimensional drawing on its product page. The outline (19 x 19 mm, stub with the
header), the mounting holes and the header pad row are copied from the BME688 breakout's drawing (Pimoroni's
same-size Breakout Garden board with the same 5-pin header, from the same schematic family). The sensor, the
Qwiic connector and the regulator are placed by eye, so their positions are not measured.
The pad order is from the schematic's J2 pin names (5V, SDA_5V, SCL_5V, pin 2 not connected, GND)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
pcb = kit.outline_board("pcb", [(-9.5, 9.5), (9.5, 9.5), (9.5, -3.5), (7.6, -3.5), (7.6, -9.5), (-7.6, -9.5), (-7.6, -3.5), (-9.5, -3.5)], BT, kit.mat("pcb_bme280", (0.02, 0.02, 0.025), 0, .5))
for (x, y) in [(-6.8, 6.8), (6.8, 6.8)]:
    kit.drill(pcb, 1.3, x, y)
    kit.torus("hole_ring", 1.65, 0.16, x, y, BT, P["tin"])
kit.box("sensor_body", 2.5, 2.5, 0.9, 0.0, 6.5, BT, kit.mat("bme280_can", (0.08, 0.08, 0.09), 0.2, .4), 0.1)
kit.box("qwiic", 4.35, 5.9, 2.5, -7.0, 0.4, BT, P["white"], 0.2)
kit.box("regulator", 2.0, 2.0, 0.9, -2.0, -1.0, BT, P["ic"], 0.1)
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
kit.export()
