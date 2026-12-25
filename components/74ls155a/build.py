"""74LS155A dual 2-to-4 decoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1C', '1G', 'B', '1Y3', '1Y2', '1Y1', '1Y0', 'GND', '2Y0', '2Y1', '2Y2', '2Y3', 'A', '2G', '2C', 'VCC'], 'SN74LS155A', 'TI', wide=False)
kit.export()
