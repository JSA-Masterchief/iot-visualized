"""Waveshare Pico-2CH-RS485. Units: mm. Z up, board bottom at z=0, USB end toward +Y, front face up.
Board 21 x 52.5 mm (wiki specification or dimension picture). The 2x20 female socket under the board follows the
Pico footprint: 2.54 mm pitch, 17.78 mm between rows, pin 1 top left. The socket is centred on the board because
the wiki gives no header position (approximate). Display, chips and buttons are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 21, 52.5, BT, 0, 0, 0, kit.mat("pcb_ws_hat", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("socket_left", 2.54, 48.26, 8.5, -8.89, 0, -8.5, P["plastic"], 0.0)
kit.box("socket_right", 2.54, 48.26, 8.5, 8.89, 0, -8.5, P["plastic"], 0.0)
# open face of the sockets (down): 40 square contact openings, each with a gold contact
for _i in range(20):
    for _x in (-8.89, 8.89):
        kit.box("socket_mouth", 1.5, 1.5, 0.06, _x, -24.13 + _i * 2.54, -8.56, P["ic"])
        kit.box("socket_contact", 0.9, 0.9, 0.1, _x, -24.13 + _i * 2.54, -8.6, P["gold"])
kit.box("transceiver", 5.0, 4.0, 1.2, 0, 0, BT, kit.mat("ic_sp3", (0.03, 0.03, 0.035), 0, .4), 0.0)
kit.box("terminal_ch0", 10.5, 8.5, 9.5, -5.0, -21.5, BT, P["green"], 0.3)
kit.box("terminal_ch1", 10.5, 8.5, 9.5, 5.0, 21.5, BT, P["green"], 0.3)
kit.box("jumper_ch0", 2.6, 7.6, 2.5, -1.0, -14.5, BT, kit.mat("jumper_yellow", (0.9, 0.7, 0.05), 0, .5), 0.1)
kit.box("jumper_ch1", 2.6, 7.6, 2.5, 1.0, 14.5, BT, kit.mat("jumper_yellow", (0.9, 0.7, 0.05), 0, .5), 0.1)
kit.pin_anchor("VSYS", 12.39, 21.59, -4.25)
kit.pin_anchor("GND_38", 12.39, 19.05, -4.25)
kit.pin_anchor("GP0", -12.39, 24.13, -4.25)
kit.pin_anchor("GP1", -12.39, 21.59, -4.25)
kit.pin_anchor("GP4", -12.39, 11.43, -4.25)
kit.pin_anchor("GP5", -12.39, 8.89, -4.25)
kit.part_anchor("transceiver", 0, 0, 2.8)
kit.part_anchor("connector", 5.0, 21.5, BT + 9.5)
kit.part_anchor("socket", 0, -18.0, -4.25)
# W9 review applied
kit.export()
