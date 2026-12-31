"""74HCT153 dual 4-to-1 data selector/multiplexer (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1E', 'S1', '1I3', '1I2', '1I1', '1I0', '1Y', 'GND', '2Y', '2I0', '2I1', '2I2', '2I3', 'S0', '2E', 'VCC'], '74HCT153', 'TI CD74HCT153', wide=False)
kit.export()
