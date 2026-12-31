"""Joy-IT SBC-SSR01 4-channel solid state relay board. Units: mm. Z up, board bottom at z=0.
Board 57 x 55 mm is from the datasheet (height 23 mm). The six control terminals DC+, DC-, CH1-CH4 along one edge and the eight
load terminals SW1-SW4 along the other are placed by eye in the order of the manual's wiring picture."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(57.0, 55.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['DC_POS', 'DC_NEG', 'CH1', 'CH2', 'CH3', 'CH4'], -6.35, -24.50, BT, direction='x', label_side=1, label_text={'DC_POS': 'DC+', 'DC_NEG': 'DC-', 'CH1': 'CH1', 'CH2': 'CH2', 'CH3': 'CH3', 'CH4': 'CH4'})
fam.header_row(['SW1_LOAD', 'SW1_P', 'SW2_LOAD', 'SW2_P', 'SW3_LOAD', 'SW3_P', 'SW4_LOAD', 'SW4_P'], -8.89, 24.50, BT, direction='x', label_side=-1, label_text={'SW1_LOAD': 'SW1 LOAD', 'SW1_P': 'SW1 P', 'SW2_LOAD': 'SW2 LOAD', 'SW2_P': 'SW2 P', 'SW3_LOAD': 'SW3 LOAD', 'SW3_P': 'SW3 P', 'SW4_LOAD': 'SW4 LOAD', 'SW4_P': 'SW4 P'})
kit.box("ssr_body_0", 9.0, 18.0, 10.0, -18.0, 0.0, BT, P["ic"], 0.3)
kit.box("ssr_body_1", 9.0, 18.0, 10.0, -6.0, 0.0, BT, P["ic"], 0.3)
kit.box("ssr_body_2", 9.0, 18.0, 10.0, 6.0, 0.0, BT, P["ic"], 0.3)
kit.box("ssr_body_3", 9.0, 18.0, 10.0, 18.0, 0.0, BT, P["ic"], 0.3)
kit.part_anchor("ssr_relays", 0.0, 0.0, 11.6)
kit.part_anchor("ssr_fuses", 0.0, 8.0, 6.6)
kit.export()
