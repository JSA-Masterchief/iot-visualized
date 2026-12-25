"""Waveshare Pico-RTC-DS3231. Units: mm. Z up, board bottom at z=0, USB end toward +Y, front face up.
Board 21 x 52 mm (wiki specification or dimension picture). The 2x20 female socket under the board follows the
Pico footprint: 2.54 mm pitch, 17.78 mm between rows, pin 1 top left. The socket is centred on the board because
the wiki gives no header position (approximate). Display, chips and buttons are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 21, 52, BT, 0, 0, 0, kit.mat("pcb_ws_hat", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("socket_left", 2.54, 48.26, 8.5, -8.89, 0, -8.5, P["plastic"], 0.0)
kit.box("socket_right", 2.54, 48.26, 8.5, 8.89, 0, -8.5, P["plastic"], 0.0)
# open face of the sockets (down): 40 square contact openings, each with a gold contact
for _i in range(20):
    for _x in (-8.89, 8.89):
        kit.box("socket_mouth", 1.5, 1.5, 0.06, _x, -24.13 + _i * 2.54, -8.56, P["ic"])
        kit.box("socket_contact", 0.9, 0.9, 0.1, _x, -24.13 + _i * 2.54, -8.6, P["gold"])
kit.box("ds3231", 6.0, 6.0, 1.2, 0, 2.0, BT, kit.mat("ic_ds3231", (0.03, 0.03, 0.035), 0, .4), 0.0)
kit.cyl("cr1220_holder", 7.2, 1.2, 0, -10.0, BT, P["steel"], 40)
kit.cyl("cr1220", 6.25, 2.0, 0, -10.0, BT + 1.2, P["steel"], 40)
kit.pin_anchor("3V3", 12.39, 13.97, -4.25)
kit.pin_anchor("GND_18", -12.39, -19.05, -4.25)
kit.pin_anchor("GP20", 12.39, -11.43, -4.25)
kit.pin_anchor("GP21", 12.39, -8.89, -4.25)
kit.part_anchor("rtc", 0, 2.0, 2.8)
kit.part_anchor("battery", 0, -10.0, 4.8)
kit.part_anchor("socket", 0, -18.0, -4.25)
kit.export()
