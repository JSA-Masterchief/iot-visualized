"""74ALS574B octal D flip-flop, 3-state, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE', '1D', '2D', '3D', '4D', '5D', '6D', '7D', '8D', 'GND', 'CLK', '8Q', '7Q', '6Q', '5Q', '4Q', '3Q', '2Q', '1Q', 'VCC'], 'SN74ALS574B', 'TI', wide=False)
kit.export()
