"""CD4094B 8-bit shift-and-store register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['STB', 'DATA', 'CLK', 'Q1', 'Q2', 'Q3', 'Q4', 'VSS', 'QS', 'QSB', 'Q8', 'Q7', 'Q6', 'Q5', 'OE', 'VDD'], 'CD4094B', 'TI CD4094B', wide=False)
kit.export()
