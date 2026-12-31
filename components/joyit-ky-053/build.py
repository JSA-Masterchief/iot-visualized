"""Joy-IT KY-053 4-channel 16 bit ADC (COM-KY053ADC). Units: mm. Z up, board bottom at z=0.
Board 18 x 28 mm is from the datasheet. One 10-pin header column VDD, GND, SCL, SDA, ADDR, ALRT, A0-A3, in the order of the
labels in the manual's Raspberry Pi wiring picture and table. The chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.0, 28.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VDD', 'GND', 'SCL', 'SDA', 'ADDR', 'ALRT', 'A0', 'A1', 'A2', 'A3'], 6.50, 12.00, BT, direction='y', label_side=1, label_text={'VDD': 'VDD', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'ADDR': 'ADDR', 'ALRT': 'ALRT', 'A0': 'A0', 'A1': 'A1', 'A2': 'A2', 'A3': 'A3'})
kit.box("adc_chip", 3.0, 4.0, 1.0, -3.0, 4.0, BT, P["ic"], 0.05)
kit.part_anchor("adc_chip", -3.0, 4.0, 2.6)
kit.export()
