"""DFRobot Fermion voice recorder module (DFR0745). Units: mm. Z up, board bottom at z=0.
Board 26 x 30 mm from the wiki. The eight-pin header is on the -Y edge in the wiki's numbered order: 1 VIN (+), 2 GND (-),
3 RX, 4 TX, 5 SPK+, 6 SPK-, 7 PLAY, 8 REC. The microphone, speaker and buttons are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(26.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VIN', 'GND', 'RX', 'TX', 'SPKP', 'SPKN', 'PLAY', 'REC'], -8.89, -11.0, BT, direction='x', label_side=1, label_text={'VIN': '+', 'GND': '-', 'RX': 'RX', 'TX': 'TX', 'SPKP': 'SPK+', 'SPKN': 'SPK-', 'PLAY': 'PLAY', 'REC': 'REC'})
kit.cyl("microphone", 2.5, 2.0, -5.0, 3.0, BT, P["steel"], 20)
kit.box("flash_ic", 5.0, 5.0, 1.2, 4.0, 3.0, BT, P["ic"], 0.1)
kit.cyl("speaker_pad", 2.5, 0.8, 0.0, -6.0, BT, P["steel"], 20)
kit.part_anchor("microphone", -5.0, 3.0, 3.6)
kit.part_anchor("flash_ic", 4.0, 3.0, 2.8)
kit.part_anchor("speaker_pad", 0.0, -6.0, 2.4000000000000004)
kit.export()
