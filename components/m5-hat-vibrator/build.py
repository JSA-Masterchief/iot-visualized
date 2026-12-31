"""M5Stack Hat Vibrator. Units: mm, Z up, board bottom at z=0.
Overall size 24 x 21 x 14 mm: exact, from the Product Size line on the M5Stack docs page.
The eight Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24, 21, 14
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("motor", 12, 12, 10, 0, 0, PCB_T, P["steel"], 0.2)
kit.part_anchor("motor", 0, 0, PCB_T + 10)
kit.cyl("pad_1", 0.45, 0.05, -8.89, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -8.89, -8.0, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -6.35, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_2", -6.35, -8.0, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -3.81, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("MOTOR", -3.81, -8.0, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -1.27, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_4", -1.27, -8.0, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, 1.27, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_5", 1.27, -8.0, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, 3.81, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", 3.81, -8.0, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, 6.35, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_7", 6.35, -8.0, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, 8.89, -8.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_8", 8.89, -8.0, PCB_T + 0.6)
kit.export()
