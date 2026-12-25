"""74HC423 dual retriggerable monostable multivibrator with reset, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A1N', 'B1', 'R1N', 'Q1N', 'Q2', 'CX2', 'RXCX2', 'GND', 'A2N', 'B2', 'R2N', 'Q2N', 'Q1', 'CX1', 'RXCX1', 'VCC'], 'CD74HC423', 'TI CD74HC423 / CD74HC123', wide=False)
kit.export()
