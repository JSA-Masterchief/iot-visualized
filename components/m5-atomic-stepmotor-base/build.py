"""M5Stack Atomic Stepmotor Base. Units: mm, Z up, board bottom at z=0.
Overall size 48 x 24 x 18 mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 48, 24, 18
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
kit.box("drv8825", 8, 8, 1.5, -12, 0, PCB_T, P["ic"], 0.2)
kit.box("terminal", 12, 10, 8, 14, 0, PCB_T, P["white"], 0.2)
kit.part_anchor("drv8825", -12, 0, PCB_T + 1.5)
kit.part_anchor("terminal", 14, 0, PCB_T + 8)
kit.cyl("pad_1", 0.45, 0.05, -18.0, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("3V3", -18.0, 1.27, PCB_T + 0.6)
kit.cyl("pad_2", 0.45, 0.05, -15.46, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("RESET", -15.46, -1.27, PCB_T + 0.6)
kit.cyl("pad_3", 0.45, 0.05, -15.46, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("EN", -15.46, 1.27, PCB_T + 0.6)
kit.cyl("pad_4", 0.45, 0.05, -12.92, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("FAULT", -12.92, -1.27, PCB_T + 0.6)
kit.cyl("pad_5", 0.45, 0.05, -12.92, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("STEP", -12.92, 1.27, PCB_T + 0.6)
kit.cyl("pad_6", 0.45, 0.05, -10.38, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("5V", -10.38, -1.27, PCB_T + 0.6)
kit.cyl("pad_7", 0.45, 0.05, -10.38, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("DIR", -10.38, 1.27, PCB_T + 0.6)
kit.cyl("pad_8", 0.45, 0.05, -7.84, -1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("GND", -7.84, -1.27, PCB_T + 0.6)
kit.cyl("pad_9", 0.45, 0.05, -7.84, 1.27, PCB_T, P["gold"], 16)
kit.pin_anchor("PWR_ADC", -7.84, 1.27, PCB_T + 0.6)
kit.export()
