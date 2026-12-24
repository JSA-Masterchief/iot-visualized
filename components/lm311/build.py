"""LM311 comparator, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['EMIT', 'INP', 'INM', 'VCCM', 'BAL', 'STRB', 'COL', 'VCCP'], 'LM311P', 'TI', wide=False)
kit.export()
