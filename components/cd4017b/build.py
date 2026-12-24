"""CD4017B decade counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q5', 'Q1', 'Q0', 'Q2', 'Q6', 'Q7', 'Q3', 'VSS', 'Q8', 'Q4', 'Q9', 'CARRY', 'INH', 'CLK', 'RST', 'VDD'], 'CD4017BE', 'TI', wide=False)
kit.export()
