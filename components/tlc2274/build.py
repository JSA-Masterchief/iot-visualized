"""TLC2274 quad low-power CMOS op-amp, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUTA', 'INAM', 'INAP', 'VP', 'INBP', 'INBM', 'OUTB', 'OUTC', 'INCM', 'INCP', 'VM', 'INDP', 'INDM', 'OUTD'], 'TLC2274', 'TI', wide=False)
kit.export()
