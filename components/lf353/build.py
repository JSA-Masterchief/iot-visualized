"""LF353 dual JFET op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'IN1N', 'IN1P', 'VNEG', 'IN2P', 'IN2N', 'OUT2', 'VPOS'], 'LF353', 'Dual JFET op amp (LF353)', wide=False)
kit.export()
