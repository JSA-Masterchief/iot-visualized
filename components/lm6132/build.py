"""LM6132 dual rail-to-rail op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT_A', 'INN_A', 'INP_A', 'VM', 'INP_B', 'INN_B', 'OUT_B', 'VP'], 'LM6132', 'Dual rail-to-rail op amp', wide=False)
kit.export()
