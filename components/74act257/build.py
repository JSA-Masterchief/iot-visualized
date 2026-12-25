"""CD74ACT257 quad 2-to-1 data selector/multiplexer, 3-state outputs, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['S', '1I0', '1I1', '1Y', '2I0', '2I1', '2Y', 'GND', '3Y', '3I1', '3I0', '4Y', '4I1', '4I0', 'OE', 'VCC'], 'CD74ACT257', 'TI CD74ACT257', wide=False)
kit.export()
