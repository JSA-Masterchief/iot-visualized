"""CD4019B quad AND-OR select gate, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B4', 'A3', 'B3', 'A2', 'B2', 'A1', 'B1', 'VSS', 'KA', 'D1', 'D2', 'D3', 'D4', 'KB', 'A4', 'VDD'], 'CD4019B', 'TI CD4019B', wide=False)
kit.export()
