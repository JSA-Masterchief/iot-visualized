"""CD4516B binary presettable up/down counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['PE', 'Q4', 'P4', 'P1', 'CI', 'Q1', 'CO', 'VSS', 'RST', 'UD', 'Q2', 'P2', 'P3', 'Q3', 'CLK', 'VDD'], 'CD4516B', 'TI CD4510B and CD4516B', wide=False)
kit.export()
