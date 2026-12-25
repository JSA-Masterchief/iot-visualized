"""74HC253 dual 4-to-1 data selector, 3-state, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1OE', 'B', '1C3', '1C2', '1C1', '1C0', '1Y', 'GND', '2Y', '2C0', '2C1', '2C2', '2C3', 'A', '2OE', 'VCC'], 'SN74HC253', 'TI', wide=False)
kit.export()
