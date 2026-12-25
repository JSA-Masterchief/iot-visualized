"""CD4028B BCD-to-decimal decoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q4', 'Q2', 'Q0', 'Q7', 'Q9', 'Q5', 'Q6', 'VSS', 'Q8', 'A', 'D', 'C', 'B', 'Q1', 'Q3', 'VDD'], 'CD4028B', 'TI CD4028B', wide=False)
kit.export()
