"""74HC154 4-to-16 line decoder, DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 15.24 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Y0', 'Y1', 'Y2', 'Y3', 'Y4', 'Y5', 'Y6', 'Y7', 'Y8', 'Y9', 'Y10', 'GND', 'Y11', 'Y12', 'Y13', 'Y14', 'Y15', 'E1', 'E2', 'A3', 'A2', 'A1', 'A0', 'VCC'], '74HC154', 'TI', wide=True)
kit.export()
