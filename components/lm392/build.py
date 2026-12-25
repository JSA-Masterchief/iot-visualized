"""LM392 op-amp and comparator, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUTA', 'INAM', 'INAP', 'GND', 'INBP', 'INBM', 'OUTB', 'VP'], 'LM392', 'TI', wide=False)
kit.export()
