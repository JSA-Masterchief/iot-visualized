"""74ALS174 hex D flip-flop with clear, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', '1Q', '1D', '2D', '2Q', '3D', '3Q', 'GND', 'CLK', '4Q', '4D', '5Q', '5D', '6D', '6Q', 'VCC'], 'SN74ALS174', 'TI', wide=False)
kit.export()
