"""MCP6002 dual 1 MHz rail-to-rail op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VOUTA', 'VINAN', 'VINAP', 'VSS', 'VINBP', 'VINBN', 'VOUTB', 'VDD'], 'MCP6002', 'Dual CMOS op amp (MCP6002)', wide=False)
kit.export()
