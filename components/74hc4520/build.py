"""74HC4520 dual binary up-counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['C1', 'E1', 'Q1_0', 'Q1_1', 'Q1_2', 'Q1_3', 'MR1', 'GND', 'C2', 'E2', 'Q2_0', 'Q2_1', 'Q2_2', 'Q2_3', 'MR2', 'VCC'], 'CD74HC4520', 'TI CD74HC4520 / CD74HC4518', wide=False)
kit.export()
