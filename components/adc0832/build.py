"""ADC0832 2-channel 8-bit ADC, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'CH0', 'CH1', 'GND', 'DI', 'DO', 'CLK', 'VCC'], 'ADC0832', '2-channel 8-bit ADC', wide=False)
kit.export()
