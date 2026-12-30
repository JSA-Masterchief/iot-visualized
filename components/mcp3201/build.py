"""MCP3201 12-bit SPI ADC (single input), DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VREF', 'INP', 'INN', 'VSS', 'CS', 'DOUT', 'CLK', 'VDD'], 'MCP3201', '12-bit SPI ADC (MCP3201)', wide=False)
kit.export()
