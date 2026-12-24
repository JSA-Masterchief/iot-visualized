"""74HC4053 triple 2-channel analog switch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B1', 'B0', 'C1', 'COMC', 'C0', 'E', 'VEE', 'GND', 'S2', 'S1', 'S0', 'A0', 'A1', 'COMA', 'COMB', 'VCC'], '74HC4053', 'TI', wide=False)
kit.export()
