"""SN74ACT574 octal D-type flip-flop with 3-state outputs, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'GND', 'CLK', 'Q8', 'Q7', 'Q6', 'Q5', 'Q4', 'Q3', 'Q2', 'Q1', 'VCC'], 'SN74ACT574', 'TI SN74ACT574', wide=False)
kit.export()
