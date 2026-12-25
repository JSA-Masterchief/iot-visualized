"""CD4044B quad 3-state R/S latch (NAND type), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q4', 'NC_2', 'S1', 'R1', 'EN', 'R2', 'S2', 'VSS', 'Q2', 'Q3', 'S3', 'R3', 'Q1', 'R4', 'S4', 'VDD'], 'CD4044B', 'TI CD4043B / CD4044B', wide=False)
kit.export()
