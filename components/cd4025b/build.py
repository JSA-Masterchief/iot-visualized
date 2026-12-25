"""CD4025B triple 3-input NOR gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'B', 'D', 'E', 'F', 'K', 'VSS', 'C', 'J', 'L', 'I', 'H', 'G', 'VDD'], 'CD4025B', 'TI CD4001B, CD4002B, CD4025B', wide=False)
kit.export()
