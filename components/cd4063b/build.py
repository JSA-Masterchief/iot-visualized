"""CD4063B 4-bit magnitude comparator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B3', 'LTIN', 'EQIN', 'GTIN', 'GTOUT', 'EQOUT', 'LTOUT', 'VSS', 'B0', 'A0', 'B1', 'A1', 'A2', 'B2', 'A3', 'VDD'], 'CD4063B', 'TI CD4063B', wide=False)
kit.export()
