"""SN74ACT139 dual 2-to-4 line decoder/demultiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['G1', 'A1_0', 'A1_1', 'Y1_0', 'Y1_1', 'Y1_2', 'Y1_3', 'GND', 'Y2_3', 'Y2_2', 'Y2_1', 'Y2_0', 'A2_1', 'A2_0', 'G2', 'VCC'], 'SN74ACT139', 'TI SN74ACT139', wide=False)
kit.export()
