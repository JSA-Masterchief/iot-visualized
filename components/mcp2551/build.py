"""MCP2551 high-speed CAN transceiver (DIP-8), DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['TXD', 'VSS', 'VDD', 'RXD', 'VREF', 'CANL', 'CANH', 'RS'], 'MCP2551', '', wide=False)
kit.export()
