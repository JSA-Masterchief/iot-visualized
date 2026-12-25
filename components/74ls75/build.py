"""74LS75 4-bit bistable latch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1Q_N', '1D', '2D', 'C34', 'VCC', '3D', '4D', '4Q_N', '4Q', '3Q', '3Q_N', 'GND', 'C12', '2Q_N', '2Q', '1Q'], 'SN74LS75', 'TI', wide=False)
kit.export()
