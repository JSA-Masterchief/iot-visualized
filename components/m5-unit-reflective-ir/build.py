"""M5Stack Unit Reflective IR. Units: mm, Z up.
Overall size 32.0 x 24.0 x 12.0 mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing, the pins and the chip are placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = 32.0, 24.0, 12.0
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("port", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
kit.box("chip", 6.0, 6.0, 2.0, 0.0, 0.0, H, P["ic"], 0.1)
kit.part_anchor("chip", 0.0, 0.0, H + 2.0)
kit.cyl("pin0", 0.3, 5.0, W / 2 + 3.5, -3.0, 3.0, P["gold"], 12, axis="X")
kit.cyl("pin1", 0.3, 5.0, W / 2 + 3.5, -1.0, 3.0, P["gold"], 12, axis="X")
kit.cyl("pin2", 0.3, 5.0, W / 2 + 3.5, 1.0, 3.0, P["gold"], 12, axis="X")
kit.cyl("pin3", 0.3, 5.0, W / 2 + 3.5, 3.0, 3.0, P["gold"], 12, axis="X")
kit.pin_anchor("GND", W / 2 + 6.0, -3.0, 3.0)
kit.pin_anchor("5V", W / 2 + 6.0, -1.0, 3.0)
kit.pin_anchor("DIGITAL_OUT", W / 2 + 6.0, 1.0, 3.0)
kit.pin_anchor("ANALOG_OUT", W / 2 + 6.0, 3.0, 3.0)
kit.export()
