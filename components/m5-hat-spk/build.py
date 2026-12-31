"""M5Stack Hat SPK. Units: mm, Z up, board bottom at z=0.
Overall size 25 x 24 x 14 mm: exact, from the Product Size line on the M5Stack docs page.
The eight Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 25, 24, 14
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("pam8303", 5, 5, 1.0, 0, 0, PCB_T, P["ic"], 0.2)
kit.box("speaker", 16, 16, 6, 0, 0, PCB_T, P["mesh"], 0.2)
kit.part_anchor("pam8303", 0, 0, PCB_T + 1.0)
kit.part_anchor("speaker", 0, 0, PCB_T + 6)
kit.cyl("pad_1", 0.45, 0.05, -8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -8.89, -9.5, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("IN_MINUS", -3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_4", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, 1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("SD", 1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_6", 3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, 6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", 6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, 8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_8", 8.89, -9.5, PCB_T + 0.6)
kit.export()
