"""74LS367A hex buffer, 4 and 2 outputs with separate enables, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1G', '1A1', '1Y1', '1A2', '1Y2', '1A3', '1Y3', 'GND', '1Y4', '1A4', '2Y1', '2A1', '2Y2', '2A2', '2G', 'VCC'], 'SN74LS367A', 'TI', wide=False)
kit.export()
