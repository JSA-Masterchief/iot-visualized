"""74HCT4520 dual 4-bit binary counter (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CP', '1E', '1Q0', '1Q1', '1Q2', '1Q3', '1MR', 'GND', '2CP', '2E', '2Q0', '2Q1', '2Q2', '2Q3', '2MR', 'VCC'], '74HCT4520', 'TI CD74HCT4520', wide=False)
kit.export()
