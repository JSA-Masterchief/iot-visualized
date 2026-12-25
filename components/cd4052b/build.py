"""CD4052B dual 4-channel analog multiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['YCH0', 'YCH2', 'YCOM', 'YCH3', 'YCH1', 'INH', 'VEE', 'VSS', 'B', 'A', 'XCH3', 'XCH0', 'XCOM', 'XCH1', 'XCH2', 'VDD'], 'CD4052B', 'TI CD4051B / CD4052B / CD4053B', wide=False)
kit.export()
