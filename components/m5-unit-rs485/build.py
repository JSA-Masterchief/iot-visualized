"""M5Stack Unit RS485. Units: mm, Z up.
Overall size 32.0 x 24.0 x 10.2 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing, the terminal block and the parts on top are placed by eye: approximate.
Pin order on the Grove connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = 32.0, 24.0, 10.2
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("chip", 6.0, 6.0, 1.2, -4.0, 0.0, H, P["ic"], 0.1)
kit.part_anchor("chip", -4.0, 0.0, H + 1.2)
kit.box("term", 12.0, 8.0, 6.0, -6.0, 0.0, H, P["white"], 0.1)
kit.part_anchor("term", -6.0, 0.0, H + 6.0)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = ['GND', '5V', 'UART_RX', 'UART_TX', '12V_PLUS', '12V_MINUS', 'RS485_A', 'RS485_B']
for i, pid in enumerate(PINS[:4]):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
for i, pid in enumerate(PINS[4:]):
    x = -6.0 + 4.0 * i
    kit.cyl("term%d" % i, 0.4, 3.0, x, -D / 2 - 1.5, 3.0, P["gold"], 12, axis="Y")
    kit.pin_anchor(pid, x, -D / 2 - 3.0, 3.0)
kit.export()
