"""LF356 JFET-input op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['BAL1', 'INN', 'INP', 'VNEG', 'BAL2', 'OUT', 'VPOS', 'NC'], 'LF356', 'JFET op amp (LF356)', wide=False)
kit.export()
