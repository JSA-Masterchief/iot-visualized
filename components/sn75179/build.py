"""SN75179 RS-485 full-duplex transceiver pair, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VCC', 'R', 'D', 'GND', 'Y', 'Z', 'B', 'A'], 'SN75179', 'RS-485 transceiver pair', wide=False)
kit.export()
