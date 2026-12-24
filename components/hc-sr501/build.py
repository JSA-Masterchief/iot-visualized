"""HC-SR501 PIR motion sensor. Units: mm.
Board 32 x 23 mm, 28 mm M2 screw pitch and a 23 mm Fresnel lens from the Handsontec guide;
pin order (Power, Output, Ground seen from the component side) from its pin-out figure.
Component positions on the back are approximate."""
import kit
kit.start()
P = kit.palette()
pir_green = kit.mat("pir_green", (0.02, 0.22, 0.2), 0, .5)
W, H, T = 32.0, 23.0, 1.2
board = kit.box("pcb", W, H, T, 0, 0, 0, pir_green)
for x in (-14.0, 14.0):
    kit.drill(board, 1.0, x, 0)
    kit.torus("hole_ring", 1.4, 0.15, x, 0, T, P["tin"])
lens = kit.dome("lens", 11.5, 0, 0, T + 1.6, P["white"], 0.95)
kit.cyl("lens_skirt", 11.5, 1.6, 0, 0, T, P["white"], 64)
kit.box("lens_base", 24.0, 23.0, 0.6, 0, 0, T, P["white"])
for k in range(-4, 5):                       # Fresnel facets: rings of ridges
    r = abs(k) * 1.15 + 2.0
kit.part_anchor("lens", 0, 0, T + 14.0)
# underside (components face down, viewed from below)
kit.box("pyro", 9.0, 9.0, 4.0, 0, 0, -4.0, P["steel"])
kit.part_anchor("pyro", 0, 0, -5.0)
kit.box("biss0001", 4.0, 10.0, 1.5, 5.0, 2.0, -1.5, P["ic"])
kit.part_anchor("chip", 5.0, 2.0, -2.4)
for x, nm in ((10.5, "delay"), (2.5, "sens")):
    kit.box(f"pot_{nm}", 5.0, 4.0, 3.0, x, 8.5, -3.0, kit.mat("pot_orange", (0.9, 0.55, 0.2), 0, .5))
    kit.cyl(f"pot_{nm}_screw", 1.3, 0.3, x, 8.5, -3.3, P["steel"], 24)
kit.part_anchor("delay", 10.5, 8.5, -4.2)
kit.part_anchor("sensitivity", 2.5, 8.5, -4.2)
kit.box("jumper", 2.5, 5.0, 2.5, -13.0, 8.0, -2.5, kit.mat("jumper_yellow", (0.95, 0.6, 0.05), 0, .5))
kit.part_anchor("jumper", -13.0, 8.0, -3.4)
kit.box("regulator", 6.5, 3.5, 1.6, 10.0, -6.5, -1.6, P["ic"])
for i, nm in enumerate(("GND", "OUT", "VCC")):     # from above, the order mirrors the underside view
    x = -2.54 + i * 2.54
    kit.box(f"hdr_{nm}", 2.5, 2.5, 2.5, x, -9.5, -2.5, P["plastic"], 0.15)
    kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, x, -9.5, -9.5, P["gold"])
    kit.pin_anchor(nm, x, -9.5 - (3.0 if i % 2 == 0 else 6.0), -10.5)
kit.export()
