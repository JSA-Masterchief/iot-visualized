"""M5Stack Hat PowerC. Units: mm, Z up, board bottom at z=0.
Overall size 55 x 35 x 25 mm: exact, from the Product Size line on the M5Stack docs page.
The eight Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 55, 35, 25
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("ip5209", 6, 6, 1.5, -10, 0, PCB_T, P["ic"], 0.2)
kit.box("ip3005", 4, 4, 1.0, 10, 0, PCB_T, P["ic"], 0.2)
kit.box("cell", 40, 20, 10, 0, 0, PCB_T, P["steel"], 0.2)
kit.part_anchor("ip5209", -10, 0, PCB_T + 1.5)
kit.part_anchor("ip3005", 10, 0, PCB_T + 1.0)
kit.part_anchor("cell", 0, 0, PCB_T + 10)
kit.cyl("pad_1", 0.45, 0.05, -8.89, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -8.89, -15.0, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -6.35, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -6.35, -15.0, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -3.81, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", -3.81, -15.0, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -1.27, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("INT", -1.27, -15.0, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, 1.27, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", 1.27, -15.0, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, 3.81, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("BAT", 3.81, -15.0, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, 6.35, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_7", 6.35, -15.0, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, 8.89, -15.0, PCB_T, P["gold"], 16)
kit.pin_anchor("NC_8", 8.89, -15.0, PCB_T + 0.6)
kit.export()
