"""CD4585B 4-bit magnitude comparator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B2', 'A2', 'EQOUT', 'GTIN', 'LTIN', 'EQIN', 'A1', 'VSS', 'B1', 'A0', 'B0', 'LTOUT', 'GTOUT', 'B3', 'A3', 'VDD'], 'CD4585B', 'TI CD4585B', wide=False)
kit.export()
