"""Joy-IT SEN-MMA8452Q 3-axis digital acceleration sensor. Units: mm. Z up, board bottom at z=0.
Board 35 x 20 mm and height 7 mm are from the datasheet. Six-pin header GND, VCC, SDA, SCL, INT2, INT1 as read from the board in the manual picture
(page 2, rendered at 7x and rotated). The chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(35.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SDA', 'SCL', 'INT2', 'INT1'], -6.35, -7.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SDA': 'SDA', 'SCL': 'SCL', 'INT2': 'INT2', 'INT1': 'INT1'})
kit.box("mma8452q_chip", 3.0, 3.0, 1.0, 6.0, 2.0, BT, P["ic"], 0.05)
kit.part_anchor("mma8452q_chip", 6.0, 2.0, 2.6)
kit.export()
