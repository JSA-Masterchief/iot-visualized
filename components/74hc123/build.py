"""74HC123 dual retriggerable monostable, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', '1RN', '1QN', '2Q', '2CX', '2RXCX', 'GND', '2AN', '2B', '2RN', '2QN', '1Q', '1CX', '1RXCX', 'VCC'], '74HC123', 'TI', wide=False)
kit.export()
