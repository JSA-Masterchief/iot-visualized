"""SN754410 quad half-H driver, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['EN12', 'A1', 'Y1', 'GND1', 'GND2', 'Y2', 'A2', 'VCC2', 'EN34', 'A3', 'Y3', 'GND3', 'GND4', 'Y4', 'A4', 'VCC1'], 'SN754410NE', 'TI', wide=False)
kit.export()
