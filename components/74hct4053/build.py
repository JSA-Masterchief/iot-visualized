"""74HCT4053 triple SPDT analog switch (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B1', 'B0', 'C1', 'CN', 'C0', 'E', 'VEE', 'GND', 'S2', 'S1', 'S0', 'A0', 'A1', 'AN', 'BN', 'VCC'], '74HCT4053', 'TI CD74HCT4053', wide=False)
kit.export()
