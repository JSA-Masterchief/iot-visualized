"""SN65176B differential bus transceiver (RS-422 / RS-485) Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['R', 'RE', 'DE', 'D', 'GND', 'A', 'B', 'VCC'], 'SN65176B', 'TI', wide=False)
kit.export()
