"""Joy-IT KY-051 voltage translator (TXS0104E, 4 channels). Units: mm. Z up, board bottom at z=0.
Board 24 x 17 mm is from the datasheet (height 11 mm with pins). Two header columns, left VCCb/B1-B4/OE and right VCCa/A1-A4/GND, as printed
on the board in the manual's Pinout picture. The chip is a simple SOIC-like box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(24.0, 17.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCCB', 'B1', 'B2', 'B3', 'B4', 'OE'], -9.50, 5.90, BT, direction='y', label_side=1, label_text={'VCCB': 'VCCb', 'B1': 'B1', 'B2': 'B2', 'B3': 'B3', 'B4': 'B4', 'OE': 'OE'})
fam.header_row(['VCCA', 'A1', 'A2', 'A3', 'A4', 'GND'], 9.50, 5.90, BT, direction='y', label_side=-1, label_text={'VCCA': 'VCCa', 'A1': 'A1', 'A2': 'A2', 'A3': 'A3', 'A4': 'A4', 'GND': 'GND'})
kit.box("txs0104e", 5.0, 4.5, 1.2, 0.0, 0.0, BT, P["ic"], 0.1)
kit.part_anchor("txs0104e_chip", 0.0, 0.0, 2.8)
kit.export()
