"""CD4053B triple 2-channel analog switch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['BY', 'BX', 'CY', 'CCOM', 'CX', 'INH', 'VEE', 'VSS', 'C', 'B', 'A', 'AX', 'AY', 'ACOM', 'BCOM', 'VDD'], 'CD4053B', 'TI CD4051B / CD4052B / CD4053B', wide=False)
kit.export()
