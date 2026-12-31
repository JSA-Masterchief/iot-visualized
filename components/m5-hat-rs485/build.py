"""M5Stack Hat RS485. Units: mm, Z up, board bottom at z=0.
Overall size 34.9 x 24.0 x 13.7 mm: exact, from the Product Size line on the M5Stack docs page.
The eight Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 34.9, 24.0, 13.7
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("sp485", 6, 6, 1.5, -8, 0, PCB_T, P["ic"], 0.2)
kit.box("terminal", 10, 14, 7, 10, 0, PCB_T, P["white"], 0.2)
kit.part_anchor("sp485", -8, 0, PCB_T + 1.5)
kit.part_anchor("terminal", 10, 0, PCB_T + 7)
kit.cyl("pad_1", 0.45, 0.05, -8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -8.89, -9.5, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("UART_TX", -3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_4", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, 1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("UART_RX", 1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_6", 3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, 6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_7", 6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, 8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("5V_IN", 8.89, -9.5, PCB_T + 0.6)
kit.export()
