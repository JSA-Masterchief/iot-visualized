"""M5Stack Atomic GPS Base v2.0. Units: mm, Z up, board bottom at z=0.
Overall size 48 x 24 x 17.5 mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 48, 24, 17.5
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("gnss", 18, 18, 2.5, -8, 2, PCB_T, P["ceramic"], 0.2)
kit.box("lna", 4, 4, 1.0, 9, 6, PCB_T, P["ic"], 0.2)
kit.part_anchor("gnss", -8, 2, PCB_T + 2.5)
kit.part_anchor("lna", 9, 6, PCB_T + 1.0)
kit.cyl("pad_1", 0.45, 0.05, -18.0, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_1", -18.0, 1.27, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -15.46, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_2", -15.46, -1.27, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -15.46, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("UART_TX", -15.46, 1.27, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -12.92, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_4", -12.92, -1.27, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, -12.92, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("UART_RX", -12.92, 1.27, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, -10.38, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -10.38, -1.27, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, -10.38, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("RST", -10.38, 1.27, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, -7.84, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -7.84, -1.27, PCB_T + 0.6)
kit.cyl("pad_9", 0.45, 0.05, -7.84, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_9", -7.84, 1.27, PCB_T + 0.6)
kit.export()
