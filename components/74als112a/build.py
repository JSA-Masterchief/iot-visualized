"""74ALS112A dual JK flip-flop (falling edge), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CLK', '1K', '1J', '1PRE', '1Q', '1QN', '2QN', 'GND', '2Q', '2PRE', '2J', '2K', '2CLK', '2CLR', '1CLR', 'VCC'], 'SN74ALS112A', 'TI', wide=False)
kit.export()
