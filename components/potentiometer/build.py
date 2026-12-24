"""Bourns PTV09A-1, 9 mm rotary potentiometer, vertical. Units: mm.
Pin row at 2.5 mm pitch, mounting legs and the shaft centre from KiCad
Potentiometer_Bourns_PTV09A-1_Single_Vertical (Bourns PTV09 datasheet). Shaft length approximate."""
import kit
kit.start()
P = kit.palette()
# KiCad frame: pins at x=0, y=0/-2.5/-5; shaft at (7, -2.5). Model: X = kx - 7, Y = -(ky + 2.5)
def X(kx): return kx - 7.0
def Y(ky): return -(ky + 2.5)
kit.box("body", 9.7, 12.0, 5.0, X(7.0), Y(-2.5), 0, kit.mat("pot_body", (0.08, 0.09, 0.1), 0, .5), 0.3)
kit.box("bracket", 10.2, 12.4, 0.5, X(7.0), Y(-2.5), 5.0, P["steel"])
kit.cyl("bushing", 3.5, 2.0, X(7.0), Y(-2.5), 5.5, P["steel"], 48)
kit.cyl("shaft", 3.0, 12.0, X(7.0), Y(-2.5), 7.5, kit.mat("shaft", (0.85, 0.85, 0.82), 0.2, .5), 48)
kit.box("shaft_slot", 6.2, 0.8, 1.2, X(7.0), Y(-2.5), 18.4, P["plastic"])
kit.part_anchor("shaft", X(7.0), Y(-2.5), 20.5)
kit.part_anchor("track", X(7.0) - 3.2, Y(-2.5), 3.0)
for ky in (-6.9, 1.9):
    kit.box("mount_leg", 1.0, 2.0, 6.0, X(7.0), Y(ky), -6.0, P["steel"])
for i, nm in enumerate(("CCW", "WIPER", "CW")):
    ky = -2.5 * i
    kit.box(f"pin_{nm}", 0.6, 0.6, 9.0, X(0.0), Y(ky), -8.0, P["tin"])
    kit.box(f"pin_{nm}_ext", 1.2, 0.6, 0.6, X(0.5), Y(ky), 0.4, P["tin"])
    kit.pin_anchor(nm, X(0.0) - 2.5, Y(ky), -10.0)
kit.export()
