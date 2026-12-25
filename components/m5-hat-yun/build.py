"""M5Stack Hat Yun. Units: mm, Z up, board bottom at z=0.
Overall size 75.0 x 55.0 x 5.0 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 75.0, 55.0, 5.0
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("sht20", 6.0, 6.0, 1.5, -26.0, 0.0, PCB_T, P["white"], 0.1)
kit.part_anchor("sht20", -26.0, 0.0, PCB_T + 1.5)
kit.box("mcu", 6.0, 6.0, 1.5, 0.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("mcu", 0.0, 0.0, PCB_T + 1.5)
kit.box("bmp280", 4.0, 4.0, 1.2, 24.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("bmp280", 24.0, 0.0, PCB_T + 1.2)
kit.box("leds", 40.0, 8.0, 0.8, 0.0, 16.0, PCB_T, P["white"], 0.1)
kit.part_anchor("leds", 0.0, 16.0, PCB_T + 0.8)
kit.cyl("pad_5V_IN", 0.45, 0.05, -8.89, -25.0, PCB_T, P["gold"], 16)
kit.pin_anchor("5V_IN", -8.89, -25.0, PCB_T + 0.6)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -25.0, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -25.0, PCB_T + 0.6)
kit.cyl("pad_I2C_SDA", 0.45, 0.05, -1.27, -25.0, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -1.27, -25.0, PCB_T + 0.6)
kit.cyl("pad_I2C_SCL", 0.45, 0.05, 3.81, -25.0, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", 3.81, -25.0, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -25.0, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -25.0, PCB_T + 0.6)
kit.export()
