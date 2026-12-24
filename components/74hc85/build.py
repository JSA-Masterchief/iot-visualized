"""74HC85 4-bit magnitude comparator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B3', 'LT_IN', 'EQ_IN', 'GT_IN', 'GT_OUT', 'EQ_OUT', 'LT_OUT', 'GND', 'B0', 'A0', 'B1', 'A1', 'A2', 'B2', 'A3', 'VCC'], '74HC85', 'TI', wide=False)
kit.export()
