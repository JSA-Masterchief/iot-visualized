"""74HC73 dual J-K flip-flop with clear, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CP', '1R', '1K', 'VCC', '2CP', '2R', '2J', '2QN', '2Q', '2K', 'GND', '1Q', '1QN', '1J'], 'CD74HC73', 'TI', wide=False)
kit.export()
