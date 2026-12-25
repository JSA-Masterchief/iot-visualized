"""CD4075B triple 3-input OR gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['C', 'B', 'F', 'E', 'D', 'K', 'VSS', 'A', 'J', 'L', 'I', 'H', 'G', 'VDD'], 'CD4075B', 'TI CD4071B, CD4072B, CD4075B', wide=False)
kit.export()
