"""74HCT174 hex D flip-flop with clear (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['MR', 'Q0', 'D0', 'D1', 'Q1', 'D2', 'Q2', 'GND', 'CP', 'Q3', 'D3', 'Q4', 'D4', 'D5', 'Q5', 'VCC'], '74HCT174', 'TI CD74HCT174', wide=False)
kit.export()
