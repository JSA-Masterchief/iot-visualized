"""CD4071B quad OR gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B', 'A', 'J', 'K', 'D', 'C', 'VSS', 'F', 'E', 'L', 'M', 'H', 'G', 'VDD'], 'CD4071B', 'TI', wide=False)
kit.export()
