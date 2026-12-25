"""CD74ACT157 quad 2-to-1 data selector/multiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['S', '1A', '1B', '1Y', '2A', '2B', '2Y', 'GND', '3Y', '3B', '3A', '4Y', '4B', '4A', 'G', 'VCC'], 'CD74ACT157', 'TI CD74ACT157', wide=False)
kit.export()
