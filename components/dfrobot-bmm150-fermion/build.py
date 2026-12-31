"""DFRobot Fermion BMM150 triaxial magnetometer (SEN0419). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki's specification table gives no board size on this page, so this 20 x 20 mm outline is a
placeholder. The eight pins are in two rows on the -Y and +Y edges in the wiki's numbered order: row one (-Y edge) 1 VCC,
2 SCK, 3 SDI, 4 SDO; row two (+Y edge) 5 CS, 6 PS, 7 DRDY, 8 INT. The magnetometer chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'SCK', 'SDI', 'SDO'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'SCK': 'SCK', 'SDI': 'SDI', 'SDO': 'SDO'})
fam.header_row(['CS', 'PS', 'DRDY', 'INT'], -3.81, 8.5, BT, direction='x', label_side=1, label_text={'CS': 'CS', 'PS': 'PS', 'DRDY': 'DRDY', 'INT': 'INT'})
kit.box("bmm150_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT, P["ceramic"], 0.1)
kit.part_anchor("mag_chip", 0.0, 0.0, 2.6)
kit.export()
