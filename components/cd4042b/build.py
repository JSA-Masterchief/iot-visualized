"""CD4042B quad clocked D latch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q4', 'Q1', 'Q1N', 'D1', 'CLK', 'POL', 'D2', 'VSS', 'Q2N', 'Q2', 'Q3', 'Q3N', 'D3', 'D4', 'Q4N', 'VDD'], 'CD4042B', 'TI CD4042B', wide=False)
kit.export()
