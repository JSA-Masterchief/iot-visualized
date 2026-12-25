"""74LS279A quadruple S-R latch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1R', '1S1', '1S2', '1Q', '2R', '2S', '2Q', 'GND', '3Q', '3R', '3S1', '3S2', '4Q', '4R', '4S', 'VCC'], 'SN74LS279A', 'TI', wide=False)
kit.export()
