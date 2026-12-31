"""M5Stack Atomic Port ABC Base. Units: mm, Z up, board bottom at z=0.
Overall size 64 x 24 x 29 mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 64, 24, 29
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("grove_a", 10, 14, 7, -20, 0, PCB_T, P["white"], 0.2)
kit.box("grove_b", 10, 14, 7, 0, 0, PCB_T, P["white"], 0.2)
kit.box("grove_c", 10, 14, 7, 20, 0, PCB_T, P["white"], 0.2)
kit.part_anchor("grove_a", -20, 0, PCB_T + 7)
kit.part_anchor("grove_b", 0, 0, PCB_T + 7)
kit.part_anchor("grove_c", 20, 0, PCB_T + 7)
kit.cyl("pad_1", 0.45, 0.05, -26.0, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -26.0, 1.27, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -23.46, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PORT_A", -23.46, -1.27, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -23.46, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PORT_C", -23.46, 1.27, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -20.92, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PORT_A_4", -20.92, -1.27, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, -20.92, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PORT_C_5", -20.92, 1.27, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, -18.38, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -18.38, -1.27, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, -18.38, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PORT_B", -18.38, 1.27, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, -15.84, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -15.84, -1.27, PCB_T + 0.6)
kit.cyl("pad_9", 0.45, 0.05, -15.84, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PORT_B_9", -15.84, 1.27, PCB_T + 0.6)
kit.export()
