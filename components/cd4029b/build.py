"""CD4029B presettable up/down counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['PE', 'Q4', 'J4', 'J1', 'CI', 'Q1', 'CO', 'VSS', 'BD', 'UD', 'Q2', 'J2', 'J3', 'Q3', 'CLK', 'VDD'], 'CD4029B', 'TI CD4029B', wide=False)
kit.export()
