"""74HC4538 dual retriggerable monostable, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CX1', 'RXCX1', 'R1N', 'A1', 'B1N', 'Q1', 'Q1N', 'GND', 'Q2N', 'Q2', 'B2N', 'A2', 'R2N', 'RXCX2', 'CX2', 'VCC'], '74HC4538', 'TI', wide=False)
kit.export()
