"""ATmega328P (DIP), DIP-28. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['PC6', 'PD0', 'PD1', 'PD2', 'PD3', 'PD4', 'VCC', 'GND8', 'PB6', 'PB7', 'PD5', 'PD6', 'PD7', 'PB0', 'PB1', 'PB2', 'PB3', 'PB4', 'PB5', 'AVCC', 'AREF', 'GND22', 'PC0', 'PC1', 'PC2', 'PC3', 'PC4', 'PC5'], 'ATMEGA328P', '-PU', wide=False)
kit.export()
