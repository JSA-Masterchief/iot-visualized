"""MCP3204 4-channel 12-bit SPI ADC, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CH0', 'CH1', 'CH2', 'CH3', 'NC1', 'NC2', 'DGND', 'CS', 'DIN', 'DOUT', 'CLK', 'AGND', 'VREF', 'VDD'], 'MCP3204', '4-channel 12-bit SPI ADC (MCP3204)', wide=False)
kit.export()
