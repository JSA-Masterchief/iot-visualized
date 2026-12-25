"""CD4521B 24-stage frequency divider, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Q24', 'RST', 'VSS2', 'OUT2', 'VDD2', 'IN2', 'OUT1', 'VSS', 'IN1', 'Q18', 'Q19', 'Q20', 'Q21', 'Q22', 'Q23', 'VDD'], 'CD4521B', 'TI CD4521B', wide=False)
kit.export()
