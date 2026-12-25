"""M5Stack Unit QRCode. Units: mm, Z up.
Overall size 65.8 x 27.2 x 18.4 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 65.8, 27.2, 18.4
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("camera", 14, 14, 10, -18, 0, H, P["ic"], 0.1)
kit.part_anchor("camera", -18, 0, H + 10)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'SDA', 'SCL']
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
