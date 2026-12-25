"""NE5534 low-noise operational amplifier, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['BAL', 'INN', 'INP', 'VCCN', 'COMP', 'OUT', 'VCCP', 'COMPB'], 'NE5534', 'TI NE5534', wide=False)
kit.export()
