"""M5Stack Hat Mini JoyC. Units: mm, Z up, board bottom at z=0.
Overall size 81.1 x 36.0 x 24.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 81.1, 36.0, 24.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("stick", 10.0, 10.0, 8.0, -20.0, 0.0, PCB_T, P["steel"], 0.1)
kit.part_anchor("stick", -20.0, 0.0, PCB_T + 8.0)
kit.box("pcb2", 30.0, 26.0, 1.0, 16.0, 0.0, PCB_T, P["pcb"], 0.1)
kit.part_anchor("pcb2", 16.0, 0.0, PCB_T + 1.0)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -15.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -15.5, PCB_T + 0.6)
kit.cyl("pad_BAT", 0.45, 0.05, -3.81, -15.5, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", -3.81, -15.5, PCB_T + 0.6)
kit.cyl("pad_SDA", 0.45, 0.05, -1.27, -15.5, PCB_T, P["gold"], 16)
kit.pin_anchor("SDA", -1.27, -15.5, PCB_T + 0.6)
kit.cyl("pad_SCL", 0.45, 0.05, 3.81, -15.5, PCB_T, P["gold"], 16)
kit.pin_anchor("SCL", 3.81, -15.5, PCB_T + 0.6)
kit.cyl("pad_5V", 0.45, 0.05, 6.35, -15.5, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", 6.35, -15.5, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -15.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -15.5, PCB_T + 0.6)
kit.export()
