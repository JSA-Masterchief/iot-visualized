"""CD4049UB hex inverting buffer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VCC', 'G', 'A', 'H', 'B', 'I', 'C', 'VSS', 'D', 'J', 'E', 'K', 'NC_13', 'F', 'L', 'NC_16'], 'CD4049UB', 'TI CD4049UB and CD4050B', wide=False)
kit.export()
