"""74HCT367 hex buffer with 3-state outputs (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE1', '1A', '1Y', '2A', '2Y', '3A', '3Y', 'GND', '4Y', '4A', '5Y', '5A', '6Y', '6A', 'OE2', 'VCC'], '74HCT367', 'TI CD74HCT367', wide=False)
kit.export()
