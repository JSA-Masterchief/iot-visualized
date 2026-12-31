"""M5Stack Atomic Audio-3.5 Base. Units: mm, Z up, board bottom at z=0.
Overall size 48 x 24 x 17.5 mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 48, 24, 17.5
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("codec", 6, 6, 1.0, -8, 4, PCB_T, P["ic"], 0.2)
kit.box("amp", 4, 4, 1.0, 2, 4, PCB_T, P["ic"], 0.2)
kit.box("jack", 7, 9, 6.0, 14, 0, PCB_T, P["steel"], 0.2)
kit.part_anchor("codec", -8, 4, PCB_T + 1.0)
kit.part_anchor("amp", 2, 4, PCB_T + 1.0)
kit.part_anchor("jack", 14, 0, PCB_T + 6.0)
kit.cyl("pad_1", 0.45, 0.05, -18.0, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -18.0, 1.27, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -15.46, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SCL", -15.46, -1.27, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -15.46, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("DSDIN", -15.46, 1.27, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -12.92, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SDA", -12.92, -1.27, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, -12.92, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("LRCK", -12.92, 1.27, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, -10.38, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -10.38, -1.27, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, -10.38, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("ASDOUT", -10.38, 1.27, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, -7.84, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -7.84, -1.27, PCB_T + 0.6)
kit.cyl("pad_9", 0.45, 0.05, -7.84, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("SCLK", -7.84, 1.27, PCB_T + 0.6)
kit.export()
