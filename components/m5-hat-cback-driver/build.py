"""M5Stack Hat CBack Driver. Units: mm, Z up, board bottom at z=0.
Overall size 23.7 x 49.2 x 21.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 23.7, 49.2, 21.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("mcu", 6.0, 6.0, 1.5, -6.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("mcu", -6.0, 0.0, PCB_T + 1.5)
kit.box("servos", 12.0, 20.0, 12.0, 8.0, 0.0, PCB_T, P["plastic"], 0.1)
kit.part_anchor("servos", 8.0, 0.0, PCB_T + 12.0)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -22.1, PCB_T + 0.6)
kit.cyl("pad_BAT", 0.45, 0.05, -3.81, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", -3.81, -22.1, PCB_T + 0.6)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -1.27, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -1.27, -22.1, PCB_T + 0.6)
kit.cyl("pad_INPUT", 0.45, 0.05, 1.27, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("INPUT", 1.27, -22.1, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, 3.81, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", 3.81, -22.1, PCB_T + 0.6)
kit.cyl("pad_5V", 0.45, 0.05, 6.35, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", 6.35, -22.1, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -22.1, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -22.1, PCB_T + 0.6)
kit.export()
