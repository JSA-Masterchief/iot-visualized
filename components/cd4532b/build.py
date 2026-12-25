"""CD4532B 8-input priority encoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D4', 'D5', 'D6', 'D7', 'EI', 'Q2', 'Q1', 'VSS', 'Q0', 'D0', 'D1', 'D2', 'D3', 'GS', 'EO', 'VDD'], 'CD4532B', 'TI CD4532B', wide=False)
kit.export()
