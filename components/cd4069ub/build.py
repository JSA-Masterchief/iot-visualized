"""CD4069UB hex inverter, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'GN', 'B', 'HN', 'C', 'IN', 'VSS', 'JN', 'D', 'KN', 'E', 'LN', 'F', 'VDD'], 'CD4069UB', 'TI', wide=False)
kit.export()
