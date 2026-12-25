"""74LS73A dual J-K flip-flop with clear, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CLK', '1CLR', '1K', 'VCC', '2CLK', '2CLR', '2J', '2QN', '2Q', '2K', 'GND', '1Q', '1QN', '1J'], 'SN74LS73A', 'TI', wide=False)
kit.export()
