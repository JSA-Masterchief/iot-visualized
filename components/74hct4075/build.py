"""74HCT4075 triple 3-input OR gate (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['2A', '2B', '1A', '1B', '1C', '1Y', 'GND', '2C', '2Y', '3Y', '3A', '3B', '3C', 'VCC'], '74HCT4075', 'TI CD74HCT4075', wide=False)
kit.export()
