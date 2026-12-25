"""M5Stack ATOM Matrix. Units: mm, Z up, board bottom at z=0.
Overall size 24.0 x 24.0 x 13.8 mm: exact, from the Product Size line on the M5Stack docs page.
Pad positions: read by eye from the docs' top-view PinMap picture: approximate, within about 0.5 mm.
The shell, chips and buttons are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24.0, 24.0, 13.8
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("shell", 16.0, 16.0, 6.0, 0.0, 0.0, PCB_T, P["white"], 0.1)
kit.part_anchor("shell", 0.0, 0.0, PCB_T + 6.0)
kit.box("grove", 8.0, 4.0, 3.5, 0.0, -10.2, PCB_T, P["white"], 0.1)
kit.part_anchor("grove", 0.0, -10.2, PCB_T + 3.5)
# 5 x 5 LED matrix: a dark panel on top of the shell with 25 lit cells (cell pitch by eye)
kit.box("matrix_panel", 14.4, 14.4, 0.3, 0.0, 0.0, PCB_T + 6.0, P["ic"], 0.05)
for _i in range(5):
    for _j in range(5):
        kit.box("matrix_cell", 1.8, 1.8, 0.2, (_i - 2) * 2.7, (_j - 2) * 2.7, PCB_T + 6.3, P["silk"], 0.05)
kit.part_anchor("matrix", 0.0, 0.0, PCB_T + 6.5)

kit.cyl("pad_P3V3", 0.45, 0.05, -9.0, 5.08, PCB_T, P["gold"], 16)
kit.pin_anchor("P3V3", -9.0, 5.08, PCB_T + 0.6)
kit.cyl("pad_G22", 0.45, 0.05, -9.0, 2.54, PCB_T, P["gold"], 16)
kit.pin_anchor("G22", -9.0, 2.54, PCB_T + 0.6)
kit.cyl("pad_G19", 0.45, 0.05, -9.0, 0.0, PCB_T, P["gold"], 16)
kit.pin_anchor("G19", -9.0, 0.0, PCB_T + 0.6)
kit.cyl("pad_G23", 0.45, 0.05, -9.0, -2.54, PCB_T, P["gold"], 16)
kit.pin_anchor("G23", -9.0, -2.54, PCB_T + 0.6)
kit.cyl("pad_G33", 0.45, 0.05, -9.0, -5.08, PCB_T, P["gold"], 16)
kit.pin_anchor("G33", -9.0, -5.08, PCB_T + 0.6)
kit.cyl("pad_G21", 0.45, 0.05, 9.0, 2.54, PCB_T, P["gold"], 16)
kit.pin_anchor("G21", 9.0, 2.54, PCB_T + 0.6)
kit.cyl("pad_G25", 0.45, 0.05, 9.0, 0.0, PCB_T, P["gold"], 16)
kit.pin_anchor("G25", 9.0, 0.0, PCB_T + 0.6)
kit.cyl("pad_P5V", 0.45, 0.05, 9.0, -2.54, PCB_T, P["gold"], 16)
kit.pin_anchor("P5V", 9.0, -2.54, PCB_T + 0.6)
kit.cyl("pad_GND_R", 0.45, 0.05, 9.0, -5.08, PCB_T, P["gold"], 16)
kit.pin_anchor("GND_R", 9.0, -5.08, PCB_T + 0.6)
kit.cyl("pad_GND_G", 0.45, 0.05, -3.0, -10.2, PCB_T, P["gold"], 16)
kit.pin_anchor("GND_G", -3.0, -10.2, PCB_T + 0.6)
kit.cyl("pad_P5V_G", 0.45, 0.05, -1.0, -10.2, PCB_T, P["gold"], 16)
kit.pin_anchor("P5V_G", -1.0, -10.2, PCB_T + 0.6)
kit.cyl("pad_G26", 0.45, 0.05, 1.0, -10.2, PCB_T, P["gold"], 16)
kit.pin_anchor("G26", 1.0, -10.2, PCB_T + 0.6)
kit.cyl("pad_G32", 0.45, 0.05, 3.0, -10.2, PCB_T, P["gold"], 16)
kit.pin_anchor("G32", 3.0, -10.2, PCB_T + 0.6)
kit.export()
