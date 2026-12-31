"""Joy-IT KY-016 RGB LED module (COM-KY016RGBLED). Units: mm. Z up, board bottom at z=0.
Board size 10 x 10 mm is from the datasheet. Pin order is the datasheet pin list: Pin 1 GND, Pin 2 red,
Pin 3 green, Pin 4 blue. The 5 mm LED is a simple dome."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(10.0, 10.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'R', 'G', 'B'], -3.81, -2.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'R': 'R', 'G': 'G', 'B': 'B'})
kit.cyl("rgb_led_dome", 2.5, 5.0, 0.0, 0.5, BT, P["white"], 24)
kit.part_anchor("rgb_led", 0.0, 0.5, 6.6)
kit.export()
