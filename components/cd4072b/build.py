"""CD4072B dual 4-input OR gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['J', 'A', 'B', 'C', 'D', 'NC_6', 'VSS', 'NC_8', 'E', 'F', 'G', 'H', 'K', 'VDD'], 'CD4072B', 'TI CD4071B, CD4072B, CD4075B', wide=False)
kit.export()
