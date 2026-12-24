"""CD4013B dual D flip-flop, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q1', 'Q1N', 'CLK1', 'RST1', 'D1', 'SET1', 'VSS', 'SET2', 'D2', 'RST2', 'CLK2', 'Q2N', 'Q2', 'VDD'], 'CD4013B', 'TI', wide=False)
kit.export()
