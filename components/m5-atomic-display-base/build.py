"""M5Stack Atomic Display Base. Units: mm, Z up, board bottom at z=0.
Overall size 64 x 24 x 29 mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 64, 24, 29
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("fpga", 14, 14, 2.5, -10, 0, PCB_T, P["ic"], 0.2)
kit.box("lt8618", 8, 8, 1.2, 12, 0, PCB_T, P["ic"], 0.2)
kit.part_anchor("fpga", -10, 0, PCB_T + 2.5)
kit.part_anchor("lt8618", 12, 0, PCB_T + 1.2)
kit.cyl("pad_1", 0.45, 0.05, -26.0, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -26.0, 1.27, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -23.46, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SCL", -23.46, -1.27, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -23.46, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SPI_MISO", -23.46, 1.27, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -20.92, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("I2C_SDA", -20.92, -1.27, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, -20.92, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SPI_MOSI", -20.92, 1.27, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, -18.38, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -18.38, -1.27, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, -18.38, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SPI_CLK", -18.38, 1.27, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, -15.84, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -15.84, -1.27, PCB_T + 0.6)
kit.cyl("pad_9", 0.45, 0.05, -15.84, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("CS", -15.84, 1.27, PCB_T + 0.6)
kit.export()
