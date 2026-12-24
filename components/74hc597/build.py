"""74HC597 8-bit shift register with input storage, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'GND', 'Q7', 'MR', 'SHCP', 'STCP', 'PL', 'DS', 'D0', 'VCC'], '74HC597', 'TI', wide=False)
kit.export()
