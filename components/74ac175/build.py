"""CD74AC175 quad D-type flip-flop with clear, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', '1Q', '1QN', '1D', '2D', '2QN', '2Q', 'GND', 'CLK', '3Q', '3QN', '3D', '4D', '4QN', '4Q', 'VCC'], 'CD74AC175', 'TI CD74AC175', wide=False)
kit.export()
