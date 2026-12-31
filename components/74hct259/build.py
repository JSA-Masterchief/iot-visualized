"""74HCT259 8-bit addressable latch (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['S0', 'S1', 'S2', 'Q0', 'Q1', 'Q2', 'Q3', 'GND', 'Q4', 'Q5', 'Q6', 'Q7', 'D', 'G', 'CLR', 'VCC'], '74HCT259', 'TI CD74HCT259', wide=False)
kit.export()
