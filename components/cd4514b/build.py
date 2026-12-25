"""CD4514B 4-bit latch and 4-to-16 line decoder (outputs high on select), DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['STB', 'D1', 'D2', 'S7', 'S6', 'S5', 'S4', 'S3', 'S1', 'S2', 'S0', 'VSS', 'S13', 'S12', 'S15', 'S14', 'S9', 'S8', 'S11', 'S10', 'D3', 'D4', 'INH', 'VDD'], 'CD4514B', 'TI CD4514B / CD4515B', wide=False)
kit.export()
