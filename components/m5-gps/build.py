"""M5Stack Unit GPS. Units: mm, Z up.
Overall size 48 x 24 x 8 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 48, 24, 8
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("module", 22, 16, 3, -10, 0, H, P["ic"], 0.1)
kit.part_anchor("module", -10, 0, H + 3)
kit.box("antenna", 14, 14, 2, 14, 0, H, P["ceramic"], 0.1)
kit.part_anchor("antenna", 14, 0, H + 2)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'UART_RX', 'UART_TX']
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
