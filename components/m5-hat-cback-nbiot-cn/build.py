"""M5Stack Hat CBack NBIoT-CN. Units: mm, Z up, board bottom at z=0.
Overall size 68 x 24 x 21 mm: exact, from the Product Size line on the M5Stack docs page.
The eight Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 68, 24, 21
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("sim7020c", 16, 16, 2.5, -16, 0, PCB_T, P["ic"], 0.2)
kit.box("sma", 8, 8, 8, 18, 0, PCB_T, P["gold"], 0.2)
kit.part_anchor("sim7020c", -16, 0, PCB_T + 2.5)
kit.part_anchor("sma", 18, 0, PCB_T + 8)
kit.cyl("pad_1", 0.45, 0.05, -8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -8.89, -9.5, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_2", -6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("UART_RX", -3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("UART_TX", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, 1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("PWRKEY", 1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", 3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, 6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", 6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, 8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_8", 8.89, -9.5, PCB_T + 0.6)
kit.export()
