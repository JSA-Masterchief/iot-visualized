"""CD4543B BCD-to-seven-segment latch/decoder/driver, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['LD', 'C', 'B', 'D', 'A', 'PH', 'BL', 'VSS', 'a', 'b', 'c', 'd', 'e', 'g', 'f', 'VDD'], 'CD4543B', 'TI CD4543B', wide=False)
kit.export()
