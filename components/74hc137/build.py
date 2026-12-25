"""74HC137 3-to-8 line decoder with address latches (active-LOW outputs), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A0', 'A1', 'A2', 'LE', 'OE1', 'OE0', 'Y7', 'GND', 'Y6', 'Y5', 'Y4', 'Y3', 'Y2', 'Y1', 'Y0', 'VCC'], 'CD74HC137', 'TI CD74HC137 / CD74HC237', wide=False)
kit.export()
