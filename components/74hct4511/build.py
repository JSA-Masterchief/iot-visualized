"""74HCT4511 BCD to 7-segment latch/decoder/driver (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D1', 'D2', 'LT', 'BL', 'LE', 'D3', 'D0', 'GND', 'SEG_E', 'SEG_D', 'SEG_C', 'SEG_B', 'SEG_A', 'SEG_G', 'SEG_F', 'VCC'], '74HCT4511', 'TI CD74HCT4511', wide=False)
kit.export()
