"""74LS85 4-bit magnitude comparator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B3', 'ALTBIN', 'AEQBIN', 'AGTBIN', 'AGTBOUT', 'AEQBOUT', 'ALTBOUT', 'GND', 'B0', 'A0', 'B1', 'A1', 'A2', 'B2', 'A3', 'VCC'], 'SN74LS85', 'TI', wide=False)
kit.export()
