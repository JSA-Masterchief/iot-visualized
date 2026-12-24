"""16x2 character LCD (HD44780 compatible). Units: mm.
Board 80 x 36 mm, mounting holes 75 x 31 mm, 16 pins at 2.54 mm with pin 1 8 mm from the left edge
(KiCad WC1602A footprint). Bezel, glass and character cells are approximate."""
import kit
kit.start()
P = kit.palette()
lcd_green = kit.mat("lcd_pcb", (0.02, 0.25, 0.08), 0, .5)
# KiCad frame: pin 1 at (0,0), board x -8..72, y -2.5..33.5. Model: X = kx - 32, Y = 15.5 - ky
def X(kx): return kx - 32.0
def Y(ky): return 15.5 - ky
board = kit.box("pcb", 80.0, 36.0, 1.6, 0, 0, 0, lcd_green)
for kx, ky in ((-5.5, 0), (-5.5, 31.0), (69.5, 31.0), (69.5, 0)):
    kit.drill(board, 1.25, X(kx), Y(ky))
    kit.torus("hole_ring", 1.6, 0.2, X(kx), Y(ky), 1.6, P["tin"])
kit.box("bezel", 71.0, 24.2, 7.0, 0, -1.0, 1.6, P["steel"], 0.2)
kit.box("glass", 64.5, 16.0, 0.3, 0, -1.0, 8.6, kit.mat("lcd_glass", (0.35, 0.6, 0.12), 0, .25))
on = kit.mat("lcd_on", (0.05, 0.1, 0.05), 0, .6)
msg = ["IoT Visualized  ", "every pin, in 3D"]
for row, line in enumerate(msg):
    for col, ch in enumerate(line):
        cx, cy = -27.5 + col * 3.65, 2.0 - row * 5.05 - 1.0
        kit.box("cell", 2.95, 4.35, 0.02, cx, cy, 8.9, kit.mat("cell", (0.3, 0.55, 0.1), 0, .3))
        if ch != " ":
            t = kit.text(ch, 3.2, cx, cy, 8.93, on)
kit.part_anchor("glass", 0, -1.0, 9.5)
kit.box("controller_blob", 14.0, 14.0, 1.5, -18.0, -1.0, -1.5, P["ic"])
kit.box("controller_blob2", 14.0, 14.0, 1.5, 18.0, -1.0, -1.5, P["ic"])
kit.part_anchor("controller", -18.0, -1.0, -2.6)
kit.box("backlight", 4.0, 26.0, 3.0, 37.0, -1.0, 1.6, kit.mat("led_diffuser", (0.9, 0.9, 0.85), 0, .4))
kit.part_anchor("backlight", 37.0, -1.0, 5.4)
names = ["VSS", "VDD", "V0", "RS", "RW", "E", "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "A", "K"]
for i, nm in enumerate(names):
    kx = i * 2.54
    kit.cyl("pad", 0.9, 0.04, X(kx), Y(0), 1.6, P["gold"], 20)
    kit.box(f"hdr_{nm}", 2.5, 2.5, 2.5, X(kx), Y(0), -2.5, P["plastic"], 0.12)
    kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, X(kx), Y(0), -9.0, P["gold"])
    kit.text(str(i + 1), 0.9, X(kx), Y(0) - 1.9, 1.62, P["silk"])
    kit.pin_anchor(nm, X(kx), Y(0) + (3.0 if i % 2 == 0 else 6.0), 1.8)
kit.export()
