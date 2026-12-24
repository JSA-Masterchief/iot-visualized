"""74HC4066 quad analog switch, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['S1A', 'S1B', 'S2B', 'S2A', 'C2', 'C3', 'GND', 'S3A', 'S3B', 'S4B', 'S4A', 'C4', 'C1', 'VCC'], '74HC4066', 'TI', wide=False)
kit.export()
