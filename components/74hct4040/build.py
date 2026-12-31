"""74HCT4040 12-stage binary ripple counter (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q12', 'Q6', 'Q5', 'Q7', 'Q4', 'Q3', 'Q2', 'GND', 'Q1', 'CP', 'MR', 'Q9', 'Q8', 'Q10', 'Q11', 'VCC'], '74HCT4040', 'TI CD74HCT4040', wide=False)
kit.export()
