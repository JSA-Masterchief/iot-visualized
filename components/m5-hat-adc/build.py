"""M5Stack Hat ADC. Units: mm, Z up, board bottom at z=0.
Overall size 24.9 x 24.0 x 13.7 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24.9, 24.0, 13.7
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("adc", 5.0, 5.0, 1.0, -4.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("adc", -4.0, 0.0, PCB_T + 1.0)
kit.box("terminal", 8.0, 6.0, 6.0, 6.0, 0.0, PCB_T, P["plastic"], 0.1)
kit.part_anchor("terminal", 6.0, 0.0, PCB_T + 6.0)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -9.5, PCB_T + 0.6)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", 3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -9.5, PCB_T + 0.6)
kit.export()
