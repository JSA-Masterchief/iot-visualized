"""CD4518B dual BCD up-counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLKA', 'ENA', 'Q1A', 'Q2A', 'Q3A', 'Q4A', 'RSTA', 'VSS', 'CLKB', 'ENB', 'Q1B', 'Q2B', 'Q3B', 'Q4B', 'RSTB', 'VDD'], 'CD4518B', 'TI CD4518B and CD4520B', wide=False)
kit.export()
