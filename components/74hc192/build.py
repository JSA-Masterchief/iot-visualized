"""74HC192 BCD decade up/down counter (two clocks), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['P1', 'Q1', 'Q0', 'CPD', 'CPU', 'Q2', 'Q3', 'GND', 'P3', 'P2', 'PL', 'TCU', 'TCD', 'MR', 'P0', 'VCC'], '74HC192', 'TI', wide=False)
kit.export()
