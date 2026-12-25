"""SN74ACT126 quad bus buffer with 3-state outputs, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1OE', '1A', '1Y', '2OE', '2A', '2Y', 'GND', '3Y', '3A', '3OE', '4Y', '4A', '4OE', 'VCC'], 'SN74ACT126', 'TI SN74ACT126', wide=False)
kit.export()
