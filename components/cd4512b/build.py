"""CD4512B 8-channel data selector, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'VSS', 'D7', 'INH', 'A', 'B', 'C', 'SEL', 'DIS', 'VDD'], 'CD4512B', 'TI CD4512B', wide=False)
kit.export()
