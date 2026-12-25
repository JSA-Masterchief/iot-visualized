"""M5Stack Hat Proto. Units: mm, Z up, board bottom at z=0.
Overall size 35.0 x 24.0 x 13.7 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 35.0, 24.0, 13.7
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("grid", 30.0, 19.0, 0.3, 0.0, 1.0, PCB_T, P["pcb_blue"], 0.1)
kit.part_anchor("grid", 0.0, 1.0, PCB_T + 0.3)
kit.cyl("pad_5V_IN", 0.45, 0.05, -8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("5V_IN", -8.89, -9.5, PCB_T + 0.6)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_BAT", 0.45, 0.05, -3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", -3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_G0", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("G0", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_G36", 0.45, 0.05, 1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("G36", 1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_G26", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("G26", 3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_5V", 0.45, 0.05, 6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", 6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -9.5, PCB_T + 0.6)
kit.export()
