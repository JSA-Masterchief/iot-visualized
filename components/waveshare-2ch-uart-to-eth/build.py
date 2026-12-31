"""Waveshare 2-CH UART to Ethernet module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Dimensions 53.00 x 22.00 mm are from the wiki. The 12-pin header is drawn by eye along one edge, in the wiki's pinout order.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(53.0, 22.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['5V', 'GND', 'RST1', 'RESET', 'TXD1', 'TXD2', 'RXD1', 'RXD2', 'CFG0', 'RUN', 'DIR1', 'DIR2'], -13.97, -8.5, BT, direction="x", label_side=1, label_text={'5V': '5V', 'GND': 'GND', 'RST1': 'RST1', 'RESET': 'RESET', 'TXD1': 'TXD1', 'TXD2': 'TXD2', 'RXD1': 'RXD1', 'RXD2': 'RXD2', 'CFG0': 'CFG0', 'RUN': 'RUN', 'DIR1': 'DIR1', 'DIR2': 'DIR2'})
kit.box("panel", 45.0, 14.0, 1.2, 0.0, 2.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 2.0, BT + 2.6)
kit.export()
