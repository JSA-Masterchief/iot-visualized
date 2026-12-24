"""MCP41010 digital potentiometer, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'SCK', 'SI', 'VSS', 'PA0', 'PW0', 'PB0', 'VDD'], 'MCP41010', 'MCP', wide=False)
kit.export()
