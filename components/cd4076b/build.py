"""CD4076B 4-bit D register with 3-state outputs, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OM', 'ON', 'Q1', 'Q2', 'Q3', 'Q4', 'CLK', 'VSS', 'G1', 'G2', 'D4', 'D3', 'D2', 'D1', 'RST', 'VDD'], 'CD4076B', 'TI CD4076B', wide=False)
kit.export()
