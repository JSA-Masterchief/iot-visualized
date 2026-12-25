"""74HC75 dual 2-bit transparent latch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1Q0N', '1D0', '1D1', '2E', 'VCC', '2D0', '2D1', '2Q1N', '2Q1', '2Q0', '2Q0N', 'GND', '1E', '1Q1N', '1Q1', '1Q0'], 'CD74HC75', 'TI', wide=False)
kit.export()
