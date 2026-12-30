"""MCP23008 I/O expander, DIP-18. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SCL', 'SDA', 'A2', 'A1', 'A0', 'RESET', 'NC', 'INT', 'VSS', 'GP0', 'GP1', 'GP2', 'GP3', 'GP4', 'GP5', 'GP6', 'GP7', 'VDD'], 'MCP23008', '-P', wide=False)
kit.export()
