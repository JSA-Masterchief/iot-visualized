"""TL081 single FET-input op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['NC1', 'INN', 'INP', 'VNEG', 'NC2', 'OUT', 'VPOS', 'NC3'], 'TL081', 'Single FET-input op amp (TL081)', wide=False)
kit.export()
