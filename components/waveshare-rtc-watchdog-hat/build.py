"""Waveshare RTC WatchDog HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 30.5 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 30.5, BT, (0.03, 0.14, 0.42), [(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 11.5, -8.5, P["plastic"], 0.2)
kit.box("ds3231", 6.0, 6.0, 1.5, -22.0, -2.0, BT, P["ic"], 0.1)
kit.box("max705", 4.0, 4.0, 1.5, -10.0, -2.0, BT, P["ic"], 0.1)
kit.box("battery_holder", 20.0, 10.0, 4.0, 14.0, -6.0, BT, P["plastic"], 0.2)
kit.pin_anchor("5V", -24.13, 12.77, -4.25)
kit.pin_anchor("GND_6", -19.05, 12.77, -4.25)
kit.pin_anchor("GPIO2", -21.59, 10.23, -4.25)
kit.pin_anchor("GPIO3", -19.05, 10.23, -4.25)
kit.pin_anchor("GPIO4", -16.51, 10.23, -4.25)
kit.part_anchor("ds3231", -22.0, -2.0, 3.1)
kit.part_anchor("max705", -10.0, -2.0, 3.1)
kit.part_anchor("battery_holder", 14.0, -6.0, 5.6)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
kit.export()
