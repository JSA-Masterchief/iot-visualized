"""SN74ACT244 octal buffer/line driver with 3-state outputs, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE1', 'A1_1', 'Y2_4', 'A1_2', 'Y2_3', 'A1_3', 'Y2_2', 'A1_4', 'Y2_1', 'GND', 'A2_1', 'Y1_4', 'A2_2', 'Y1_3', 'A2_3', 'Y1_2', 'A2_4', 'Y1_1', 'OE2', 'VCC'], 'SN74ACT244', 'TI SN74ACT244', wide=False)
kit.export()
