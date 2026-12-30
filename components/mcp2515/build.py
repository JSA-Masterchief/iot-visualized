"""MCP2515 stand-alone CAN controller (DIP-18), DIP-18. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['TXCAN', 'RXCAN', 'CLKOUT', 'TX0RTS', 'TX1RTS', 'TX2RTS', 'OSC2', 'OSC1', 'VSS', 'RX1BF', 'RX0BF', 'INT', 'SCK', 'SI', 'SO', 'CS', 'RESET', 'VDD'], 'MCP2515', '', wide=False)
kit.export()
