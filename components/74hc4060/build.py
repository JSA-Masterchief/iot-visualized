"""74HC4060 oscillator and divider, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q12', 'Q13', 'Q14', 'Q6', 'Q5', 'Q7', 'Q4', 'GND', 'CLKO', 'CLKO_N', 'CLKI', 'CLR', 'Q9', 'Q8', 'Q10', 'VCC'], '74HC4060', 'TI', wide=False)
kit.export()
