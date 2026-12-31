"""74HCT221 dual monostable multivibrator with reset (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1AN', '1B', '1RN', '1QN', '2Q', '2CX', '2RCX', 'GND', '2AN', '2B', '2RN', '2QN', '1Q', '1CX', '1RCX', 'VCC'], '74HCT221', 'TI CD74HCT221', wide=False)
kit.export()
