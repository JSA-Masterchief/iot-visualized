"""74HC173 quad D flip-flop, 3-state outputs, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE1', 'OE2', 'Q0', 'Q1', 'Q2', 'Q3', 'CP', 'GND', 'E1', 'E2', 'D3', 'D2', 'D1', 'D0', 'MR', 'VCC'], 'CD74HC173', 'TI', wide=False)
kit.export()
