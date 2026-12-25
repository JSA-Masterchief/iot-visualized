"""SN75189A quadruple line receiver (same datasheet as MC1489). Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1CONT', '1Y', '2A', '2CONT', '2Y', 'GND', '3Y', '3CONT', '3A', '4Y', '4CONT', '4A', 'VCC'], 'SN75189A', 'TI', wide=False)
kit.export()
