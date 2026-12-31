"""74HCT4020 14-stage binary ripple counter (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q12', 'Q13', 'Q14', 'Q6', 'Q5', 'Q7', 'Q4', 'GND', 'Q1', 'CP', 'MR', 'Q9', 'Q8', 'Q10', 'Q11', 'VCC'], '74HCT4020', 'TI CD74HCT4020', wide=False)
kit.export()
