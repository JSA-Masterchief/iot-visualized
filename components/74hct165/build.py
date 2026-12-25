"""74HCT165 8-bit parallel-in serial-out shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SHLD', 'CLK', 'E', 'F', 'G', 'H', 'QHN', 'GND', 'QH', 'SER', 'A', 'B', 'C', 'D', 'CLKINH', 'VCC'], 'SN74HCT165', 'TI', wide=False)
kit.export()
