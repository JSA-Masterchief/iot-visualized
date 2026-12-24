"""SN75176B RS-485 transceiver, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['R', 'RE', 'DE', 'D', 'GND', 'A', 'B', 'VCC'], 'SN75176B', 'TI', wide=False)
kit.export()
