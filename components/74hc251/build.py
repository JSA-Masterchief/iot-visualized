"""74HC251 8-to-1 data selector, 3-state, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D3', 'D2', 'D1', 'D0', 'Y', 'W', 'OE', 'GND', 'C', 'B', 'A', 'D7', 'D6', 'D5', 'D4', 'VCC'], 'SN74HC251', 'TI', wide=False)
kit.export()
