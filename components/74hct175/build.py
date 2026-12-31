"""74HCT175 quad D flip-flop with clear (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['MR', 'Q0', 'Q0N', 'D0', 'D1', 'Q1N', 'Q1', 'GND', 'CP', 'Q2', 'Q2N', 'D2', 'D3', 'Q3N', 'Q3', 'VCC'], '74HCT175', 'TI CD74HCT175', wide=False)
kit.export()
