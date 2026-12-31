"""74HCT4316 quad bilateral analog switch (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1Z', '1Y', '2Y', '2Z', '2S', '3S', 'E', 'GND', 'VEE', '3Z', '3Y', '4Y', '4Z', '4S', '1S', 'VCC'], '74HCT4316', 'TI CD74HCT4316', wide=False)
kit.export()
