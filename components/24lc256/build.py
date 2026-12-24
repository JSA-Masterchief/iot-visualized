"""24LC256 EEPROM, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A0', 'A1', 'A2', 'VSS', 'SDA', 'SCL', 'WP', 'VCC'], '24LC256', '-I/P', wide=False)
kit.export()
