"""M5Stack Hat PIR. Units: mm, Z up, board bottom at z=0.
Overall size 24.0 x 25.0 x 20.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24.0, 25.0, 20.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("dome", 14.0, 14.0, 9.0, 0.0, 2.0, PCB_T, P["plastic"], 0.1)
kit.part_anchor("dome", 0.0, 2.0, PCB_T + 9.0)
kit.box("pyro", 6.0, 6.0, 1.5, 0.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("pyro", 0.0, 0.0, PCB_T + 1.5)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -10.0, PCB_T + 0.6)
kit.cyl("pad_OUT", 0.45, 0.05, 1.27, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("OUT", 1.27, -10.0, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -10.0, PCB_T + 0.6)
kit.export()
