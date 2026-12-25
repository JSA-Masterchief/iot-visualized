"""CD4041UB quad true/complement buffer, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['E', 'F', 'A', 'G', 'H', 'B', 'VSS', 'K', 'L', 'C', 'M', 'N', 'D', 'VDD'], 'CD4041UB', 'TI', wide=False)
kit.export()
