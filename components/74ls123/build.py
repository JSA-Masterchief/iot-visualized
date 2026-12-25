"""74LS123 dual retriggerable monostable multivibrator, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', '1CLR', '1QN', '2Q', '2CEXT', '2REXT', 'GND', '2A', '2B', '2CLR', '2QN', '1Q', '1CEXT', '1REXT', 'VCC'], 'SN74LS123', 'TI', wide=False)
kit.export()
