"""CD4027B dual JK flip-flop, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q2', 'Q2N', 'CLK2', 'RST2', 'K2', 'J2', 'SET2', 'VSS', 'SET1', 'J1', 'K1', 'RST1', 'CLK1', 'Q1N', 'Q1', 'VDD'], 'CD4027B', 'TI', wide=False)
kit.export()
