"""74LS175 quad D flip-flop with complementary outputs, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', '1Q', '1Q_N', '1D', '2D', '2Q_N', '2Q', 'GND', 'CLK', '3Q', '3Q_N', '3D', '4D', '4Q_N', '4Q', 'VCC'], 'SN74LS175', 'TI', wide=False)
kit.export()
