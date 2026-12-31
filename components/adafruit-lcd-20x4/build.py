"""20x4 character LCD (2004A, datasheet v3.0). Units: mm. Board 98 x 60 x 13.8 mm and visible area 76 x 26 mm from the datasheet; hole positions and pin row position approximate."""
import kit
kit.start()
P = kit.palette()
blue = kit.mat("lcd_pcb", (0.02, 0.1, 0.3), 0, .5)
board = kit.box("pcb", 98.0, 60.0, 1.6, 0, 0, 0, blue)
for x, y in ((-46.5, -26.5), (46.5, -26.5), (-46.5, 26.5), (46.5, 26.5)):
    kit.drill(board, 1.25, x, y)
    kit.torus("hole_ring", 1.6, 0.2, x, y, 1.6, P["tin"])
kit.box("bezel", 87.0, 38.0, 6.0, 0, -1.0, 1.6, P["steel"], 0.2)
kit.box("glass", 76.0, 26.0, 0.3, 0, -1.0, 7.6, kit.mat("lcd_glass", (0.1, 0.2, 0.7), 0, .25))
cell = kit.mat("cell", (0.08, 0.17, 0.6), 0, .3)
for row in range(4):
    for col in range(20):
        kit.box("cell", 2.95, 4.35, 0.02, -35.0 + col * 3.7, 9.5 - row * 6.0 - 1.0, 7.95, cell)
kit.part_anchor("glass", 0, -1.0, 8.5)
kit.box("controller", 14.0, 14.0, 1.5, -20.0, -1.0, -1.5, P["ic"])
kit.part_anchor("controller", -20.0, -1.0, -2.6)
kit.box("backlight", 3.0, 36.0, 2.0, 41.0, -1.0, 1.6, kit.mat("led_diffuser", (0.9, 0.9, 0.85), 0, .4))
kit.part_anchor("backlight", 41.0, -1.0, 4.0)
names = ['VSS', 'VDD', 'V0', 'RS', 'RW', 'E', 'D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'A', 'K']
for i, nm in enumerate(names):
    x = (i - 7.5) * 2.54
    kit.cyl("pad", 0.9, 0.04, x, 26.0, 1.6, P["gold"], 20)
    kit.box(f"hdr_{nm}", 2.5, 2.5, 2.5, x, 26.0, -2.5, P["plastic"], 0.12)
    kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, x, 26.0, -9.0, P["gold"])
    kit.pin_anchor(nm, x, 26.0 + (3.0 if i % 2 == 0 else 6.0), 1.8)
kit.export()
