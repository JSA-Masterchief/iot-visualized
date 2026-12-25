"""CD4098B dual retriggerable monostable multivibrator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CX1', 'RXCX1', 'RESET1', 'TRP1', 'TRN1', 'Q1', 'Q1N', 'VSS', 'Q2N', 'Q2', 'TRN2', 'TRP2', 'RESET2', 'RXCX2', 'CX2', 'VDD'], 'CD4098B', 'TI CD4098B', wide=False)
kit.export()
