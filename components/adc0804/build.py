"""ADC0804 8-bit parallel ADC, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'RD', 'WR', 'CLK_IN', 'INTR', 'VIN_P', 'VIN_N', 'AGND', 'VREF2', 'DGND', 'DB7', 'DB6', 'DB5', 'DB4', 'DB3', 'DB2', 'DB1', 'DB0', 'CLK_R', 'VCC'], 'ADC0804', '8-bit parallel ADC', wide=False)
kit.export()
