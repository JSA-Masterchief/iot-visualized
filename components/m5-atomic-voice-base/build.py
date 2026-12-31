"""M5Stack Atomic Voice Base. Units: mm, Z up, board bottom at z=0.
Overall size 24 x 24 x 14.1 mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24, 24, 14.1
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("codec", 6, 6, 1.0, -6, 4, PCB_T, P["ic"], 0.2)
kit.box("amp", 4, 4, 1.0, 6, 4, PCB_T, P["ic"], 0.2)
kit.box("mic", 3, 3, 1.2, 0, -6, PCB_T, P["ceramic"], 0.2)
kit.part_anchor("codec", -6, 4, PCB_T + 1.0)
kit.part_anchor("amp", 6, 4, PCB_T + 1.0)
kit.part_anchor("mic", 0, -6, PCB_T + 1.2)
kit.cyl("pad_1", 0.45, 0.05, -6.0, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.0, 1.27, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -3.46, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SCL", -3.46, -1.27, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -3.46, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("DIN", -3.46, 1.27, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -0.92, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SDA", -0.92, -1.27, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, -0.92, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("LRCK", -0.92, 1.27, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, 1.62, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", 1.62, -1.27, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, 1.62, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("DOUT", 1.62, 1.27, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, 4.16, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 4.16, -1.27, PCB_T + 0.6)
kit.cyl("pad_9", 0.45, 0.05, 4.16, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SCK", 4.16, 1.27, PCB_T + 0.6)
kit.export()
