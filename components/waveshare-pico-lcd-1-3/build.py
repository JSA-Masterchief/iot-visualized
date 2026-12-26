"""Waveshare Pico-LCD-1.3. Units: mm. Z up, board bottom at z=0, USB end toward +Y, front face up.
Board 26.5 x 52 mm (wiki specification or dimension picture). The 2x20 female socket under the board follows the
Pico footprint: 2.54 mm pitch, 17.78 mm between rows, pin 1 top left. The socket is centred on the board because
the wiki gives no header position (approximate). Display, chips and buttons are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 26.5, 52, BT, 0, 0, 0, kit.mat("pcb_ws_hat", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("socket_left", 2.54, 48.26, 8.5, -8.89, 0, -8.5, P["plastic"], 0.0)
kit.box("socket_right", 2.54, 48.26, 8.5, 8.89, 0, -8.5, P["plastic"], 0.0)
# open face of the sockets (down): 40 square contact openings, each with a gold contact
for _i in range(20):
    for _x in (-8.89, 8.89):
        kit.box("socket_mouth", 1.5, 1.5, 0.06, _x, -24.13 + _i * 2.54, -8.56, P["ic"])
        kit.box("socket_contact", 0.9, 0.9, 0.1, _x, -24.13 + _i * 2.54, -8.6, P["gold"])
kit.box("lcd_glass", 23.4, 23.4, 1.4, 0, 1.9, BT, kit.mat("lcd_glass", (0.03, 0.04, 0.07), 0, .2), 0.0)
kit.pin_anchor("GND_38", 12.39, 19.05, -4.25)
kit.pin_anchor("VSYS", 12.39, 21.59, -4.25)
kit.pin_anchor("GP8", -12.39, -1.27, -4.25)
kit.pin_anchor("GP9", -12.39, -3.81, -4.25)
kit.pin_anchor("GP10", -12.39, -8.89, -4.25)
kit.pin_anchor("GP11", -12.39, -11.43, -4.25)
kit.pin_anchor("GP12", -12.39, -13.97, -4.25)
kit.pin_anchor("GP13", -12.39, -16.51, -4.25)
kit.pin_anchor("GP15", -12.39, -24.13, -4.25)
kit.pin_anchor("GP17", 12.39, -21.59, -4.25)
kit.pin_anchor("GP19", 12.39, -13.97, -4.25)
kit.pin_anchor("GP21", 12.39, -8.89, -4.25)
kit.pin_anchor("GP2", -12.39, 16.51, -4.25)
kit.pin_anchor("GP18", 12.39, -16.51, -4.25)
kit.pin_anchor("GP16", 12.39, -24.13, -4.25)
kit.pin_anchor("GP20", 12.39, -11.43, -4.25)
kit.pin_anchor("GP3", -12.39, 13.97, -4.25)
kit.part_anchor("lcd", 0, 1.9, 3.2)
kit.part_anchor("keys", 2.0, 21.8, 3.8)
kit.part_anchor("joystick", 0.0, -20.1, 5.2)
kit.part_anchor("socket", 0, -18.0, -4.25)
# W9 review additions
kit.box("joystick", 7.6, 7.6, 3.0, 0.0, -20.1, BT, P["steel"], 0.3)
kit.cyl("joystick_cap", 2.2, 1.8, 0.0, -20.1, BT + 3.0, P["ic"], 24)
kit.box("key_a", 3.7, 4.8, 1.8, 10.6, 21.8, BT, P["steel"], 0.15)
kit.cyl("key_a_cap", 1.0, 0.4, 10.6, 21.8, BT + 1.8, P["ic"], 16)
kit.box("key_b", 3.7, 4.8, 1.8, 4.6, 21.8, BT, P["steel"], 0.15)
kit.cyl("key_b_cap", 1.0, 0.4, 4.6, 21.8, BT + 1.8, P["ic"], 16)
kit.box("key_x", 3.7, 4.8, 1.8, -2.0, 21.8, BT, P["steel"], 0.15)
kit.cyl("key_x_cap", 1.0, 0.4, -2.0, 21.8, BT + 1.8, P["ic"], 16)
kit.box("key_y", 3.7, 4.8, 1.8, -9.3, 21.8, BT, P["steel"], 0.15)
kit.cyl("key_y_cap", 1.0, 0.4, -9.3, 21.8, BT + 1.8, P["ic"], 16)
kit.export()
