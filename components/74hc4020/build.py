"""74HC4020 14-stage binary counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q12', 'Q13', 'Q14', 'Q6', 'Q5', 'Q7', 'Q4', 'GND', 'Q1', 'CP', 'MR', 'Q9', 'Q8', 'Q10', 'Q11', 'VCC'], '74HC4020', 'TI', wide=False)
kit.export()
