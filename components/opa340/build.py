"""OPA340 5.5 MHz rail-to-rail CMOS op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['NC1', 'INN', 'INP', 'VNEG', 'NC2', 'OUT', 'VPOS', 'NC3'], 'OPA340', 'Rail-to-rail op amp (OPA340)', wide=False)
kit.export()
