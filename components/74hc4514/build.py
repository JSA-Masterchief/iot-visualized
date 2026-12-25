"""74HC4514 4-to-16 line decoder with input latches, DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['LE', 'A0', 'A1', 'Y7', 'Y6', 'Y5', 'Y4', 'Y3', 'Y1', 'Y2', 'Y0', 'GND', 'Y13', 'Y12', 'Y15', 'Y14', 'Y9', 'Y8', 'Y11', 'Y10', 'A2', 'A3', 'E', 'VCC'], '74HC4514', 'TI CD74HC4514', wide=False)
kit.export()
