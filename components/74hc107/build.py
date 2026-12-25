"""74HC107 dual J-K flip-flop with clear, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1J', '1QN', '1Q', '1K', '2Q', '2QN', 'GND', '2J', '2CP', '2R', '2K', '1CP', '1R', 'VCC'], 'CD74HC107', 'TI', wide=False)
kit.export()
