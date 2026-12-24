"""74HC4017 decade counter (Johnson, 10 outputs), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q5', 'Q1', 'Q0', 'Q2', 'Q6', 'Q7', 'Q3', 'GND', 'Q8', 'Q4', 'Q9', 'TC', 'CE', 'CP', 'MR', 'VCC'], '74HC4017', 'TI', wide=False)
kit.export()
