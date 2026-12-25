"""74F175 quad D flip-flop with clear, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', '1Q', '1QN', '1D', '2D', '2Q', '2QN', 'GND', 'CLK', '3QN', '3Q', '3D', '4D', '4QN', '4Q', 'VCC'], 'SN74F175', 'TI', wide=False)
kit.export()
