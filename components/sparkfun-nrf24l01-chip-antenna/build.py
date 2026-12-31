"""SparkFun WRL-00691 nRF24L01+ breakout. Units: mm. Board size is not published on the hookup guide: about 25 x 25 mm is an estimate. Pin order from the board's back silkscreen."""
import kit
kit.start()
P = kit.palette()
kit.box("pcb", 25.0, 25.0, 1.6, 0, 0, 0, kit.mat("pcb_red", (0.6, 0.02, 0.02), 0, .5))
kit.box("chip", 4.0, 4.0, 0.9, -2.0, 0, 1.6, P["ic"], 0.1)
kit.box("crystal", 3.2, 2.5, 0.8, -2.0, -6.0, 1.6, P["crystal"], 0.1)
kit.box("antenna", 6.0, 2.0, 1.0, 5.0, 7.0, 1.6, kit.mat("ant", (0.7, 0.75, 0.85), 0, .4), 0.2)
kit.part_anchor("chip", -2.0, 0, 2.7)
kit.part_anchor("antenna", 5.0, 7.0, 2.8)
names = ["GND", "IRQ", "MISO", "MOSI", "SCK", "CSN", "CE", "VCC"]
for i, nm in enumerate(names):
    y = 8.89 - i * 2.54
    kit.cyl("pad", 0.9, 0.04, -11.0, y, 1.6, P["gold"], 20)
    kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, -11.0, y, -7.4, P["gold"], 0.05)
    kit.pin_anchor(nm, -14.5 - (i % 2) * 2.0, y, 1.8)
kit.export()
