"""CD4556B dual 1-of-4 decoder (outputs low on select), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['EN1', 'A1', 'B1', 'Q0N', 'Q1N', 'Q2N', 'Q3N', 'VSS', 'Q3NB', 'Q2NB', 'Q1NB', 'Q0NB', 'B2', 'A2', 'EN2', 'VDD'], 'CD4556B', 'TI CD4555B / CD4556B', wide=False)
kit.export()
