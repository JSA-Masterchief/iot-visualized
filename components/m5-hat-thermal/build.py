"""M5Stack Hat Thermal. Units: mm, Z up, board bottom at z=0.
Overall size 25.0 x 24.0 x 13.7 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 25.0, 24.0, 13.7
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("sensor", 6.0, 6.0, 2.0, -4.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("sensor", -4.0, 0.0, PCB_T + 2.0)
kit.box("lens", 9.0, 9.0, 3.0, 5.0, 0.0, PCB_T, P["plastic"], 0.1)
kit.part_anchor("lens", 5.0, 0.0, PCB_T + 3.0)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", 3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -9.5, PCB_T + 0.6)
kit.export()
