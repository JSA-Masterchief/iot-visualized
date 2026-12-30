"""MCP3002 10-bit ADC (SPI), DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'CH0', 'CH1', 'VSS', 'DIN', 'DOUT', 'CLK', 'VDD'], 'MCP3002', '10-bit SPI ADC (MCP3002)', wide=False)
kit.export()
