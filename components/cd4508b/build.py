"""CD4508B dual 4-bit latch with 3-state outputs, DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['RSTA', 'STA', 'ODA', 'D0A', 'Q0A', 'D1A', 'Q1A', 'D2A', 'Q2A', 'D3A', 'Q3A', 'VSS', 'RSTB', 'STB', 'ODB', 'D0B', 'Q0B', 'D1B', 'Q1B', 'D2B', 'Q2B', 'D3B', 'Q3B', 'VDD'], 'CD4508B', 'TI CD4508B', wide=False)
kit.export()
