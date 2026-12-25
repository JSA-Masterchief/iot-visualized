"""CD4503B hex buffer with 3-state outputs, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['DISA', 'D1', 'Q1', 'D2', 'Q2', 'D3', 'Q3', 'VSS', 'Q4', 'D4', 'Q5', 'D5', 'Q6', 'D6', 'DISB', 'VDD'], 'CD4503B', 'TI CD4503B', wide=False)
kit.export()
