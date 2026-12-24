"""74HC147 10-to-4 priority encoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['I4', 'I5', 'I6', 'I7', 'I8', 'Y2', 'Y1', 'GND', 'Y0', 'I9', 'I1', 'I2', 'I3', 'Y3', 'NC', 'VCC'], '74HC147', 'TI', wide=False)
kit.export()
