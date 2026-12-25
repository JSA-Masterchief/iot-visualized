"""M5Stack Unit Ultrasonic-IO. Units: mm, Z up.
Overall size 56 x 24 x 15.2 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 56, 24, 15.2
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("probe", 14, 14, 12, 14, 0, H, P["steel"], 0.1)
kit.part_anchor("probe", 14, 0, H + 12)
kit.box("chip", 8, 8, 2, -14, 0, H, P["ic"], 0.1)
kit.part_anchor("chip", -14, 0, H + 2)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'TRIG', 'ECHO']
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
