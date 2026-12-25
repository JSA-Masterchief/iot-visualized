"""74HC221 dual monostable multivibrator with reset, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', '1R', '1QN', '2Q', '2CX', '2RCX', 'GND', '2A', '2B', '2R', '2QN', '1Q', '1CX', '1RCX', 'VCC'], 'CD74HC221', 'TI', wide=False)
kit.export()
