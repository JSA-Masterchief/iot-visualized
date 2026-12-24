"""MCP4822 dual 12-bit DAC, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VDD', 'CS', 'SCK', 'SDI', 'LDAC', 'VOUTB', 'VSS', 'VOUTA'], 'MCP4822', 'MCP', wide=False)
kit.export()
