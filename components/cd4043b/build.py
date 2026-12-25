"""CD4043B quad 3-state R/S latch (NOR type), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q4', 'Q1', 'R1', 'S1', 'EN', 'S2', 'R2', 'VSS', 'Q2', 'Q3', 'R3', 'S3', 'NC_13', 'S4', 'R4', 'VDD'], 'CD4043B', 'TI CD4043B / CD4044B', wide=False)
kit.export()
