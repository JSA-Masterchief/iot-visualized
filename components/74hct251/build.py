"""74HCT251 8-to-1 data selector/multiplexer, 3-state (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['I3', 'I2', 'I1', 'I0', 'Y', 'YN', 'OE', 'GND', 'S2', 'S1', 'S0', 'I7', 'I6', 'I5', 'I4', 'VCC'], '74HCT251', 'TI CD74HCT251', wide=False)
kit.export()
