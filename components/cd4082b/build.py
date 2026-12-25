"""CD4082B dual 4-input AND gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['J', 'D', 'C', 'B', 'A', 'NC_6', 'VSS', 'NC_8', 'E', 'F', 'G', 'H', 'K', 'VDD'], 'CD4082B', 'TI CD4073B, CD4081B, CD4082B', wide=False)
kit.export()
