"""M5Stack Hat DAC. Units: mm, Z up, board bottom at z=0.
Overall size 24.0 x 25.0 x 13.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24.0, 25.0, 13.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("dac", 6.0, 6.0, 1.2, -4.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("dac", -4.0, 0.0, PCB_T + 1.2)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -1.27, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -1.27, -10.0, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, 3.81, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", 3.81, -10.0, PCB_T + 0.6)
kit.cyl("pad_5V", 0.45, 0.05, 6.35, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", 6.35, -10.0, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -10.0, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -10.0, PCB_T + 0.6)
kit.export()
