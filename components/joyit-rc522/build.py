"""Joy-IT SBC-RFID-RC522 RFID reader module (MFRC522 chip). Units: mm. Z up, board bottom at z=0.
The PDF gives no board size, so the 40 x 60 mm outline is placed by eye. The eight-pin header order is the
Pin Assignment picture (1 VCC, 2 RST, 3 GND, 4 MISO, 5 MOSI, 6 SCK, 7 NSS, 8 IRQ). The antenna and chip are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 60.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'RST', 'GND', 'MISO', 'MOSI', 'SCK', 'NSS', 'IRQ'], -8.89, -27.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'RST': 'RST', 'GND': 'GND', 'MISO': 'MISO', 'MOSI': 'MOSI', 'SCK': 'SCK', 'NSS': 'NSS', 'IRQ': 'IRQ'})
kit.box("antenna_coil", 30.0, 30.0, 0.8, 0.0, 8.0, BT, P["plastic"], 0.2)
kit.box("mfrc522_chip", 7.0, 7.0, 1.0, 0.0, -10.0, BT, P["ic"], 0.1)
kit.part_anchor("antenna", 0.0, 8.0, 2.4000000000000004)
kit.part_anchor("mfrc522", 0.0, -10.0, 2.6)
kit.export()
