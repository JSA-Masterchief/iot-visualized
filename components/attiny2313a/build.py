"""ATtiny2313A (DIP-20), DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['PA2', 'PD0', 'PD1', 'PA1', 'PA0', 'PD2', 'PD3', 'PD4', 'PD5', 'GND', 'PD6', 'PB0', 'PB1', 'PB2', 'PB3', 'PB4', 'PB5', 'PB6', 'PB7', 'VCC'], 'ATTINY2313A', '', wide=False)
kit.export()
