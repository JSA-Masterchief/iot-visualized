"""CD4099B 8-bit addressable latch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q7', 'RST', 'DATA', 'WD', 'A0', 'A1', 'A2', 'VSS', 'Q0', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'VDD'], 'CD4099B', 'TI CD4099B', wide=False)
kit.export()
