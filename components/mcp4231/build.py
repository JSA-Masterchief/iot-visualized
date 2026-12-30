"""MCP4231 dual 7-bit SPI digital potentiometer, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'SCK', 'SDI', 'VSS', 'P1B', 'P1W', 'P1A', 'P0A', 'P0W', 'P0B', 'WP', 'SHDN', 'SDO', 'VDD'], 'MCP4231', 'Dual 7-bit SPI digital pot (MCP4231)', wide=False)
kit.export()
