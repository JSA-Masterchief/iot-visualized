"""CD4046B micropower phase-locked loop, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['PP', 'PC1', 'CIN', 'VCOOUT', 'INH', 'C1A', 'C1B', 'VSS', 'VCOIN', 'DEMOD', 'R1', 'R2', 'PC2', 'SIG', 'ZEN', 'VDD'], 'CD4046B', 'TI CD4046B', wide=False)
kit.export()
