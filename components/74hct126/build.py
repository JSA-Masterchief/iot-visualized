"""74HCT126 quad bus buffer, 3-state, active-HIGH enable, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE1', 'A1', 'Y1', 'OE2', 'A2', 'Y2', 'GND', 'Y3', 'A3', 'OE3', 'Y4', 'A4', 'OE4', 'VCC'], 'CD74HCT126', 'TI', wide=False)
kit.export()
