"""M5Stack Hat 8Servos. Units: mm, Z up, board bottom at z=0.
Overall size 54.0 x 24.0 x 20.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 54.0, 24.0, 20.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("mcu", 6.0, 6.0, 1.5, -14.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("mcu", -14.0, 0.0, PCB_T + 1.5)
kit.box("battery", 14.0, 10.0, 12.0, 8.0, 0.0, PCB_T, P["steel"], 0.1)
kit.part_anchor("battery", 8.0, 0.0, PCB_T + 12.0)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -3.81, -9.5, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, -1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", -1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_VIN", 0.45, 0.05, 1.27, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("VIN", 1.27, -9.5, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 3.81, -9.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 3.81, -9.5, PCB_T + 0.6)
kit.export()
