"""74LS165A 8-bit parallel-to-serial shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SH_LD', 'CLK', 'E', 'F', 'G', 'H', 'QH_N', 'GND', 'QH', 'SER', 'A', 'B', 'C', 'D', 'CLK_INH', 'VCC'], 'SN74LS165A', 'TI', wide=False)
kit.export()
