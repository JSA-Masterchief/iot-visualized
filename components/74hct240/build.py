"""74HCT240 octal inverting buffer, 3-state, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['G1OE', 'G1A1', 'G2Y4', 'G1A2', 'G2Y3', 'G1A3', 'G2Y2', 'G1A4', 'G2Y1', 'GND', 'G2A1', 'G1Y4', 'G2A2', 'G1Y3', 'G2A3', 'G1Y2', 'G2A4', 'G1Y1', 'G2OE', 'VCC'], 'SN74HCT240', 'TI', wide=False)
kit.export()
