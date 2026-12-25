"""CD40174B hex D-type flip-flop, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLEAR', 'Q1', 'D1', 'D2', 'Q2', 'D3', 'Q3', 'VSS', 'CLK', 'Q4', 'D4', 'Q5', 'D5', 'D6', 'Q6', 'VDD'], 'CD40174B', 'TI CD40174B', wide=False)
kit.export()
