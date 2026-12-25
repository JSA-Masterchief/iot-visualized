"""74HCT74 dual D flip-flop with preset and clear, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CLR', '1D', '1CLK', '1PRE', '1Q', '1QN', 'GND', '2QN', '2Q', '2PRE', '2CLK', '2D', '2CLR', 'VCC'], 'SN74HCT74', 'TI', wide=False)
kit.export()
