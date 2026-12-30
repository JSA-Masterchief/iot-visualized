"""OPA2340 dual 5.5 MHz rail-to-rail CMOS op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUTA', 'INAN', 'INAP', 'VNEG', 'INBP', 'INBN', 'OUTB', 'VPOS'], 'OPA2340', 'Dual rail-to-rail op amp (OPA2340)', wide=False)
kit.export()
