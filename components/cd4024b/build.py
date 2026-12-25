"""CD4024B 7-stage ripple counter, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLK', 'RST', 'Q7', 'Q6', 'Q5', 'Q4', 'VSS', 'NC_8', 'Q3', 'NC_10', 'Q2', 'Q1', 'NC_13', 'VDD'], 'CD4024B', 'TI CD4020B, CD4024B, CD4040B', wide=False)
kit.export()
