"""Interlink FSR 402: 13 mm round sensing area on a tail, 56 mm overall (Interlink FSR 400 series datasheet). Units: mm. Thickness and tail width approximate."""
import kit
kit.start()
P = kit.palette()
film = kit.mat("film", (0.75, 0.62, 0.32), 0.1, .45)
kit.cyl("pad", 9.0, 0.35, 0, 18.5, 0, film, 64)
kit.cyl("active", 6.5, 0.02, 0, 18.5, 0.35, kit.mat("ink", (0.12, 0.12, 0.12), 0, .6), 64)
kit.box("tail", 7.0, 35.0, 0.3, 0, -8.0, 0, film)
for x in (-1.25, 1.25):
    kit.box("trace", 0.7, 33.0, 0.02, x, -7.5, 0.3, P["steel"])
    kit.box("crimp", 1.6, 6.0, 0.8, x, -27.5, 0, P["tin"])
kit.part_anchor("active", 0, 18.5, 1.5)
kit.pin_anchor("L1", -1.25, -32.5, 0.5)
kit.pin_anchor("L2", 1.25, -36.0, 0.5)
kit.export()
