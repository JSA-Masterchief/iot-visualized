"""CD74ACT240 octal buffer/line driver, inverting, 3-state outputs, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1OE', '1A0', '2Y3', '1A1', '2Y2', '1A2', '2Y1', '1A3', '2Y0', 'GND', '2A0', '1Y3', '2A1', '1Y2', '2A2', '1Y1', '2A3', '1Y0', '2OE', 'VCC'], 'CD74ACT240', 'TI CD74ACT240', wide=False)
kit.export()
