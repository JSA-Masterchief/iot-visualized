"""LM4562 dual audio op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUTA', 'INAN', 'INAP', 'VNEG', 'INBP', 'INBN', 'OUTB', 'VPOS'], 'LM4562', 'Dual audio op amp (LM4562)', wide=False)
kit.export()
