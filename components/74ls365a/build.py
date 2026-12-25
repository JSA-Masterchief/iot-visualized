"""74LS365A hex buffer/line driver, 3-state, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['G1', 'A1', 'Y1', 'A2', 'Y2', 'A3', 'Y3', 'GND', 'Y4', 'A4', 'Y5', 'A5', 'Y6', 'A6', 'G2', 'VCC'], 'SN74LS365A', 'TI', wide=False)
kit.export()
