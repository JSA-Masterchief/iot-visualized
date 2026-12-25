"""SN75188 quadruple line driver (MC1488 and SN75188 share this datasheet). Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VCCN', '1A', '1Y', '2A', '2B', '2Y', 'GND', '3Y', '3A', '3B', '4Y', '4A', '4B', 'VCCP'], 'SN75188', 'TI', wide=False)
kit.export()
