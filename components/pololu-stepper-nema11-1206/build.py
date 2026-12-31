"""Pololu 1206 (SY28STH45-0674A) NEMA 11 stepper. Units: mm. Square 28.0 mm, length 45.0 mm from the product page; shaft, holes and leads approximate."""
import kit
kit.start()
P = kit.palette()
S_, L_ = 28.0, 45.0
kit.box("body", S_, S_, L_ - 10.0, 0, 0, 5.0, kit.mat("st_body", (0.03, 0.03, 0.035), 0, .5), 0.5)
kit.box("front", S_, S_, 5.0, 0, 0, L_ - 5.0, P["steel"], 0.5)
kit.box("back", S_, S_, 5.0, 0, 0, 0.0, P["steel"], 0.5)
kit.cyl("boss", 28.0 * 0.26, 1.5, 0, 0, L_, P["steel"], 48)
kit.cyl("shaft", 2.5, 18.0, 0, 0, L_, P["tin"], 32)
for sx in (-11.0, 11.0):
    for sy in (-11.0, 11.0):
        kit.cyl("m3_hole", 1.5, 5.2, sx, sy, L_ - 5.0, kit.mat("void", (0, 0, 0), 0, 1), 16)
kit.part_anchor("shaft", 0, 0, L_ + 18.0 + 1.0)
kit.part_anchor("coils", 0, S_ / 2 + 0.5, L_ / 2)
kit.part_anchor("mount", 11.0, 11.0, L_ + 0.5)
cols = [("BLACK", (0.02, 0.02, 0.02)), ("GREEN", (0.1, 0.65, 0.2)), ("RED", (0.85, 0.08, 0.05)), ("BLUE", (0.1, 0.2, 0.85))]
for i, (nm, col) in enumerate(cols):
    x = -3.81 + i * 2.54
    kit.cyl(f"wire_{nm}", 0.6, 22.0, x, S_ / 2 + 11.0, 3.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="Y")
    kit.pin_anchor(nm, x, S_ / 2 + 23.0, 3.0)
kit.export()
