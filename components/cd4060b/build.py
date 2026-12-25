"""CD4060B 14-stage counter and oscillator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q12', 'Q13', 'Q14', 'Q6', 'Q5', 'Q7', 'Q4', 'VSS', 'OSC_O', 'OSC_OB', 'CLK', 'RST', 'Q9', 'Q8', 'Q10', 'VDD'], 'CD4060B', 'TI CD4060B', wide=False)
kit.export()
