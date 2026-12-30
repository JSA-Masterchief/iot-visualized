"""MCP6004 quad 1 MHz rail-to-rail op amp, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VOUTA', 'VINAN', 'VINAP', 'VDD', 'VINBP', 'VINBN', 'VOUTB', 'VOUTC', 'VINCN', 'VINCP', 'VSS', 'VINDP', 'VINDN', 'VOUTD'], 'MCP6004', 'Quad CMOS op amp (MCP6004)', wide=False)
kit.export()
