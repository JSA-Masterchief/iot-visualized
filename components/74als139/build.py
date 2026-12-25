"""74ALS139 dual 2-to-4 line decoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1G', '1A', '1B', '1Y0', '1Y1', '1Y2', '1Y3', 'GND', '2Y3', '2Y2', '2Y1', '2Y0', '2B', '2A', '2G', 'VCC'], 'SN74ALS139', 'TI', wide=False)
kit.export()
