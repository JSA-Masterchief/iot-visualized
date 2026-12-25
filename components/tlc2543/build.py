"""TLC2543 12-bit serial ADC, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['AIN0', 'AIN1', 'AIN2', 'AIN3', 'AIN4', 'AIN5', 'AIN6', 'AIN7', 'AIN8', 'GND', 'AIN9', 'AIN10', 'REF_N', 'REF_P', 'CS', 'DOUT', 'DIN', 'IOCLK', 'EOC', 'VCC'], 'TLC2543', '12-bit serial ADC', wide=False)
kit.export()
