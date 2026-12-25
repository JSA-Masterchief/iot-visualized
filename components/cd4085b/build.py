"""CD4085B dual 2-wide AND-OR-INVERT gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A1', 'B1', 'E1', 'E2', 'A2', 'B2', 'VSS', 'C2', 'D2', 'INH1', 'INH2', 'C1', 'D1', 'VDD'], 'CD4085B', 'TI CD4085B', wide=False)
kit.export()
