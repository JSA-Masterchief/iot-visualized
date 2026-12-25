"""SN75160B octal general-purpose interface bus transceiver Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['TE', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'GND', 'PE', 'D8', 'D7', 'D6', 'D5', 'D4', 'D3', 'D2', 'D1', 'VCC'], 'SN75160B', 'TI', wide=False)
kit.export()
