"""M5Stack Unit Hub. Units: mm, Z up.
Overall size 32.0 x 24.0 x 10.8 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing and the connector are placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 32.0, 24.0, 10.8
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'SDA', 'SCL']
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
