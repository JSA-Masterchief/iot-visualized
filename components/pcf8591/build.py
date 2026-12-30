"""PCF8591 ADC and DAC (I2C), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['AIN0', 'AIN1', 'AIN2', 'AIN3', 'A0', 'A1', 'A2', 'VSS', 'SDA', 'SCL', 'OSC', 'EXT', 'AGND', 'VREF', 'AOUT', 'VDD'], 'PCF8591', '8-bit ADC/DAC (PCF8591)', wide=False)
kit.export()
