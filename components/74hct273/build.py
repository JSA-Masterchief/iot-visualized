"""74HCT273 octal D flip-flop with clear, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', 'Q1', 'D1', 'D2', 'Q2', 'Q3', 'D3', 'D4', 'Q4', 'GND', 'CLK', 'Q5', 'D5', 'D6', 'Q6', 'Q7', 'D7', 'D8', 'Q8', 'VCC'], 'SN74HCT273', 'TI', wide=False)
kit.export()
