"""74HC4052 dual 4-channel analog multiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B0', 'B2', 'COMB', 'B3', 'B1', 'ENB', 'VEE', 'GND', 'S1', 'S0', 'A3', 'A0', 'COMA', 'A1', 'A2', 'VCC'], '74HC4052', 'TI', wide=False)
kit.export()
