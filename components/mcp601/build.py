"""MCP601 2.8 MHz CMOS op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['NC1', 'VINN', 'VINP', 'VSS', 'NC2', 'VOUT', 'VDD', 'NC3'], 'MCP601', 'CMOS op amp (MCP601)', wide=False)
kit.export()
