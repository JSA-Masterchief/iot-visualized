"""DFRobot Gravity text-to-speech voice synthesizer module V2.0 (DFR0760). Units: mm. Z up, board bottom at z=0.
Board 42 x 32 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 D/T (I2C data or
TX), 2 C/T (I2C clock or RX), 3 GND, 4 VCC, 5 AOP, 6 AON. The speech chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC', 'AOP', 'AON'], -6.35, -10.5, BT, direction='x', label_side=1, label_text={'SDA': 'D/T', 'SCL': 'C/T', 'GND': 'GND', 'VCC': 'VCC', 'AOP': 'AOP', 'AON': 'AON'})
kit.box("speech_ic", 8.0, 8.0, 1.2, -6.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("speaker_pad", 5.0, 0.6, 10.0, 2.0, BT, P["steel"], 24)
kit.part_anchor("speech_chip", -6.0, 2.0, 2.8)
kit.part_anchor("speaker_pad", 10.0, 2.0, 2.2)
kit.export()
