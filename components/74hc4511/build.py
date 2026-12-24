"""74HC4511 BCD to 7-segment decoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D1', 'D2', 'LT', 'BL', 'LE', 'D3', 'D0', 'GND', 'e', 'd', 'c', 'b', 'a', 'g', 'f', 'VCC'], '74HC4511', 'TI', wide=False)
kit.export()
