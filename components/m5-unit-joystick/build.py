"""M5Stack Unit Joystick. Units: mm, Z up.
Overall size 48.0 x 24.0 x 32.0 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing, the terminal block and the parts on top are placed by eye: approximate.
Pin order on the Grove connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 48.0, 24.0, 32.0
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("stick", 12.0, 12.0, 10.0, 0.0, 0.0, H, P["steel"], 0.1)
kit.part_anchor("stick", 0.0, 0.0, H + 10.0)
kit.box("cap", 9.0, 9.0, 3.0, 0.0, 0.0, H, P["plastic"], 0.1)
kit.part_anchor("cap", 0.0, 0.0, H + 3.0)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'SDA', 'SCL']
for i, pid in enumerate(PINS[:4]):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
for i, pid in enumerate(PINS[4:]):
    x = -6.0 + 4.0 * i
    kit.cyl("term%d" % i, 0.4, 3.0, x, -D / 2 - 1.5, 3.0, P["gold"], 12, axis="Y")
    kit.pin_anchor(pid, x, -D / 2 - 3.0, 3.0)
kit.export()
