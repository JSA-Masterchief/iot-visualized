"""74HC4543 BCD to 7-segment latch/decoder/driver (LCD and LED), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['LD', 'D2', 'D1', 'D3', 'D0', 'PH', 'BI', 'GND', 'SEG_A', 'SEG_B', 'SEG_C', 'SEG_D', 'SEG_E', 'SEG_G', 'SEG_F', 'VCC'], 'CD74HC4543', 'TI CD74HC4543', wide=False)
kit.export()
