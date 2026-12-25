"""M5Stack Hat SPK2. Units: mm, Z up, board bottom at z=0.
Overall size 24.0 x 18.6 x 13.7 mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 24.0, 18.6, 13.7
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("amp", 4.0, 4.0, 1.0, -6.0, 0.0, PCB_T, P["ic"], 0.1)
kit.part_anchor("amp", -6.0, 0.0, PCB_T + 1.0)
kit.box("speaker", 12.0, 12.0, 4.0, 4.0, 0.0, PCB_T, P["steel"], 0.1)
kit.part_anchor("speaker", 4.0, 0.0, PCB_T + 4.0)
kit.cyl("pad_3V3", 0.45, 0.05, -6.35, -6.8, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -6.35, -6.8, PCB_T + 0.6)
kit.cyl("pad_I2S_LRCK", 0.45, 0.05, -1.27, -6.8, PCB_T, P["gold"], 16)
kit.pin_anchor("I2S_LRCK", -1.27, -6.8, PCB_T + 0.6)
kit.cyl("pad_I2S_DOUT", 0.45, 0.05, 1.27, -6.8, PCB_T, P["gold"], 16)
kit.pin_anchor("I2S_DOUT", 1.27, -6.8, PCB_T + 0.6)
kit.cyl("pad_I2S_BCLK", 0.45, 0.05, 3.81, -6.8, PCB_T, P["gold"], 16)
kit.pin_anchor("I2S_BCLK", 3.81, -6.8, PCB_T + 0.6)
kit.cyl("pad_GND", 0.45, 0.05, 8.89, -6.8, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", 8.89, -6.8, PCB_T + 0.6)
kit.export()
