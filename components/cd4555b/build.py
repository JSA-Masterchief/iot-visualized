"""CD4555B dual 1-of-4 decoder (outputs high on select), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['EN1', 'A1', 'B1', 'Q0', 'Q1', 'Q2', 'Q3', 'VSS', 'Q3B', 'Q2B', 'Q1B', 'Q0B', 'B2', 'A2', 'EN2', 'VDD'], 'CD4555B', 'TI CD4555B / CD4556B', wide=False)
kit.export()
