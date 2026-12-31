"""Joy-IT SEN-Moisture soil moisture sensor. Units: mm. Z up, board bottom at z=0.
Size 82 x 20 x 10 mm is from the datasheet. The four-pin JST connector pins GND, VCC, NC, SIG follow the datasheet numbering 1-4; the connector is shown
as a header at the top. The two probe fingers are flat boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 82.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'NC', 'SIG'], -3.81, 38.00, BT, direction='x', label_side=-1, label_text={'GND': 'GND', 'VCC': 'VCC', 'NC': 'NC', 'SIG': 'SIG'})
kit.box("probe_a", 6.0, 55.0, 0.2, -5.0, -12.0, BT, P["gold"], 0.0)
kit.box("probe_b", 6.0, 55.0, 0.2, 5.0, -12.0, BT, P["gold"], 0.0)
kit.part_anchor("probes", 0.0, -12.0, 1.8)
kit.export()
