"""74HCT4094 8-bit shift-and-store register with 3-state outputs (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['STROBE', 'DATA', 'CP', 'Q0', 'Q1', 'Q2', 'Q3', 'GND', 'QS1', 'QS2', 'Q7', 'Q6', 'Q5', 'Q4', 'OE', 'VCC'], '74HCT4094', 'TI CD74HCT4094', wide=False)
kit.export()
