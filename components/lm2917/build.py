"""LM2917 frequency-to-voltage converter, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['TACH_P', 'CP1', 'CP2_IN_P', 'EMIT', 'COL', 'VCC', 'IN_N', 'TACH_N'], 'LM2917', 'Frequency-to-voltage converter (LM2917)', wide=False)
kit.export()
