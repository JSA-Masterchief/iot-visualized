"""74HCT193 4-bit synchronous up/down counter (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['P1', 'Q1', 'Q0', 'CPD', 'CPU', 'Q2', 'Q3', 'GND', 'P3', 'P2', 'PL', 'TCU', 'TCD', 'MR', 'P0', 'VCC'], '74HCT193', 'TI CD74HCT193', wide=False)
kit.export()
