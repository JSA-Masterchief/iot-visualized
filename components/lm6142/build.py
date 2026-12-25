"""LM6142 dual rail-to-rail op-amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUTA', 'INAM', 'INAP', 'VM', 'INBP', 'INBM', 'OUTB', 'VP'], 'LM6142', 'TI', wide=False)
kit.export()
