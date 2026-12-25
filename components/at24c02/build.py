"""AT24C02 2 Kbit I2C EEPROM, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A0', 'A1', 'A2', 'GND', 'SDA', 'SCL', 'WP', 'VCC'], 'AT24C02', 'Atmel AT24C01A/02/04/08A/16A', wide=False)
kit.export()
