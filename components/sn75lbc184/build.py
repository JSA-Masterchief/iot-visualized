"""SN75LBC184 half-duplex RS-485 transceiver, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['R', 'RE', 'DE', 'D', 'GND', 'A', 'B', 'VCC'], 'SN75LBC184', 'Half-duplex RS-485 transceiver', wide=False)
kit.export()
