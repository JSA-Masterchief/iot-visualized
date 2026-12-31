"""74HCT393 dual 4-bit binary counter (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CPN', '1MR', '1Q0', '1Q1', '1Q2', '1Q3', 'GND', '2Q3', '2Q2', '2Q1', '2Q0', '2MR', '2CPN', 'VCC'], '74HCT393', 'TI CD74HCT393', wide=False)
kit.export()
