"""74HCT123 dual retriggerable monostable multivibrator (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1AN', '1B', '1RN', '1QN', '2Q', '2CX', '2RCX', 'GND', '2AN', '2B', '2RN', '2QN', '1Q', '1CX', '1RCX', 'VCC'], '74HCT123', 'TI CD74HCT123', wide=False)
kit.export()
