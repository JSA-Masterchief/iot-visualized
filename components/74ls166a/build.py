"""74LS166A 8-bit parallel-load shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SER', 'A', 'B', 'C', 'D', 'CLKINH', 'CLK', 'GND', 'CLR', 'E', 'F', 'G', 'QH', 'H', 'SHLD', 'VCC'], 'SN74LS166A', 'TI', wide=False)
kit.export()
