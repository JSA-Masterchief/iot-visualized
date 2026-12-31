"""74HCT4066 quad bilateral analog switch (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1Y', '1Z', '2Z', '2Y', '2E', '3E', 'GND', '3Y', '3Z', '4Z', '4Y', '4E', '1E', 'VCC'], '74HCT4066', 'TI CD74HCT4066', wide=False)
kit.export()
