"""MC1488 quadruple line driver (the 0 to 70 C part in the same datasheet as SN75188). Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VCCN', '1A', '1Y', '2A', '2B', '2Y', 'GND', '3Y', '3A', '3B', '4Y', '4A', '4B', 'VCCP'], 'MC1488', 'TI', wide=False)
kit.export()
