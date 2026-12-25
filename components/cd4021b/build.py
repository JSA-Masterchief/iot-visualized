"""CD4021B 8-stage static shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['P8', 'Q6', 'Q8', 'P4', 'P3', 'P2', 'P1', 'VSS', 'PS', 'CLK', 'SER', 'Q7', 'P5', 'P6', 'P7', 'VDD'], 'CD4021B', 'TI CD4014B, CD4021B', wide=False)
kit.export()
