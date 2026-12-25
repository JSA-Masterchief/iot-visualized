"""CD4511B BCD-to-seven-segment latch decoder driver, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B', 'C', 'LT', 'BL', 'LE', 'D', 'A', 'VSS', 'e', 'd', 'c', 'b', 'a', 'g', 'f', 'VDD'], 'CD4511B', 'TI CD4511B', wide=False)
kit.export()
