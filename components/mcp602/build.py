"""MCP602 dual 2.8 MHz CMOS op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VOUTA', 'VINAN', 'VINAP', 'VSS', 'VINBP', 'VINBN', 'VOUTB', 'VDD'], 'MCP602', 'Dual CMOS op amp (MCP602)', wide=False)
kit.export()
