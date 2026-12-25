"""M5Stack Unit MIC. Units: mm, Z up.
Overall size 32 x 24 x 8 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 32, 24, 8
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("mic", 8, 8, 4, -6, 0, H, P["steel"], 0.1)
kit.part_anchor("mic", -6, 0, H + 4)
kit.box("pot", 4, 4, 3, 8, 6, H, P["gold"], 0.1)
kit.part_anchor("pot", 8, 6, H + 3)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'DIGITAL_OUT', 'ANALOG_OUT']
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
