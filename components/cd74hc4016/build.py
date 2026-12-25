"""CD74HC4016 quad bilateral switch, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1Y', '1Z', '2Z', '2Y', '2E', '3E', 'GND', '3Y', '3Z', '4Z', '4Y', '4E', '1E', 'VCC'], 'CD74HC4016', 'TI', wide=False)
kit.export()
