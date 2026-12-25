"""CD4048B expandable 8-input gate, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['J', 'KD', 'H', 'G', 'F', 'E', 'KB', 'VSS', 'KC', 'KA', 'D', 'C', 'B', 'A', 'EXP', 'VDD'], 'CD4048B', 'TI CD4048B', wide=False)
kit.export()
