"""M5Stack Hat BugC. Units: mm, Z up, board bottom at z=0.
Overall size 55.0 x 40.0 x 25.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 55.0, 40.0, 25.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("mcu", 6.0, 6.0, 1.5, -12.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("mcu", -12.0, 0.0, PCB_T + 1.5)
kit.box("motor", 14.0, 9.0, 8.0, 8.0, 0.0, PCB_T, P["steel"], 0.1)
kit.part_anchor("motor", 8.0, 0.0, PCB_T + 8.0)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -5.08, -17.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -5.08, -17.5, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, -2.54, -17.5, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", -2.54, -17.5, PCB_T + 0.6)
kit.cyl("pad_3V3", 0.45, 0.05, 0.0, -17.5, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", 0.0, -17.5, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 2.54, -17.5, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 2.54, -17.5, PCB_T + 0.6)
kit.cyl("pad_BAT", 0.45, 0.05, 5.08, -17.5, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", 5.08, -17.5, PCB_T + 0.6)
kit.export()
