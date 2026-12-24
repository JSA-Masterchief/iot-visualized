"""74HC195 4-bit parallel-access shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['MR', 'J', 'KN', 'D0', 'D1', 'D2', 'D3', 'GND', 'PE', 'CP', 'Q3N', 'Q3', 'Q2', 'Q1', 'Q0', 'VCC'], '74HC195', 'TI', wide=False)
kit.export()
