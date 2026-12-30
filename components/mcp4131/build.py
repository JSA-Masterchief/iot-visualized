"""MCP4131 7-bit SPI digital potentiometer, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'SCK', 'SDISDO', 'VSS', 'P0A', 'P0W', 'P0B', 'VDD'], 'MCP4131', '7-bit SPI digital pot (MCP4131)', wide=False)
kit.export()
