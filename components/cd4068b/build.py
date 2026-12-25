"""CD4068B 8-input NAND/AND gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['K', 'A', 'B', 'C', 'D', 'NC_6', 'VSS', 'NC_8', 'E', 'F', 'G', 'H', 'J', 'VDD'], 'CD4068B', 'TI CD4068B', wide=False)
kit.export()
