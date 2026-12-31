"""74HCT4052 dual 4-channel analog multiplexer/demultiplexer (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B0', 'B2', 'BN', 'B3', 'B1', 'E', 'VEE', 'GND', 'S1', 'S0', 'A3', 'A0', 'AN', 'A1', 'A2', 'VCC'], '74HCT4052', 'TI CD74HCT4052', wide=False)
kit.export()
