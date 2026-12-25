"""74ALS109A dual JK flip-flop, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CLR', '1J', '1K', '1CLK', '1PRE', '1Q', '1QN', 'GND', '2QN', '2Q', '2PRE', '2CLK', '2K', '2J', '2CLR', 'VCC'], 'SN74ALS109A', 'TI', wide=False)
kit.export()
