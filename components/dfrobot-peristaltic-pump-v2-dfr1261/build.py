"""DFRobot Gravity peristaltic pump V2 (DFR1261). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 60 x 60 mm footprint is a PLACEHOLDER. Three control pins on the -Y edge in the wiki's table order: D (signal), - (ground), + (3.3 to 5 V logic). The 12 V DC2.1 jack is a pin on the +Y edge. The pump head and tube are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(60.0, 60.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'GND', 'VCC'], -2.54, -27.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'GND': '-', 'VCC': '+'})
kit.cyl("pump_head", 14.0, 10.0, 0.0, 12.0, BT, P["steel"], 40)
kit.box("jack_frame", 9.0, 9.0, 9.0, 22.0, 14.0, BT, P["plastic"], 0.3)
kit.pin_anchor("DC12V", 22.0, 24.0, BT + 4.0)
kit.part_anchor("pump_head", 0.0, 12.0, 11.6)
kit.export()
