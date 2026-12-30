"""onsemi BAV99LT1 (BAV99LT1/D), SOT-23, dual series switching diode. Units: mm. SOT-23 body and pad positions are simplified: outline from the Diodes DS11005 drawing
(body about 2.9 x 2.4 mm, pins 1 and 2 at the bottom, pin 3 at the top centre). Pad spacing is approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 2.0, 2.6, 1.0, 0, 0, 0.4, kit.mat("body", (0.05, 0.05, 0.06), 0, .45), 0.1)
kit.box("mark", 0.8, 0.5, 0.05, -0.3, 0.4, 1.42, kit.mat("mark", (0.9, 0.9, 0.9), 0, .4))
kit.part_anchor("die", 0, 0, 1.9)
for pid, x, y in [('P1', -0.95, -1.1), ('P2', 0.95, -1.1), ('P3', 0.0, 1.1)]:
    kit.box("lead_" + pid, 0.5, 0.6, 0.2, x, y, 0.1, P["tin"], 0.05)
    kit.pin_anchor(pid, x, y, -0.5)
kit.export()
