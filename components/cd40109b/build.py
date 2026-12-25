"""CD40109B quad low-to-high level shifter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VCC', 'ENA', 'A', 'E', 'F', 'B', 'ENB', 'VSS', 'ENC', 'C', 'G', 'NC_12', 'H', 'D', 'END', 'VDD'], 'CD40109B', 'TI CD40109B', wide=False)
kit.export()
