"""M5Stack Unit Glass. Units: mm, Z up.
Overall size 53 x 42 x 6 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 53, 42, 6
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("panel", 40, 30, 1.5, 0, 0, H, P["white"], 0.1)
kit.part_anchor("panel", 0, 0, H + 1.5)
kit.box("btn1", 4, 4, 2, -16, -14, H, P["steel"], 0.1)
kit.part_anchor("btn1", -16, -14, H + 2)
kit.box("btn2", 4, 4, 2, 16, -14, H, P["steel"], 0.1)
kit.part_anchor("btn2", 16, -14, H + 2)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'SDA', 'SCL']
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
