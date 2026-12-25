"""74LS107A dual JK flip-flop with clear, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1J', '1QB', '1Q', '1K', '2Q', '2QB', 'GND', '2J', '2CLK', '2CLR', '2K', '1CLK', '1CLR', 'VCC'], 'SN74LS107A', 'TI', wide=False)
kit.export()
