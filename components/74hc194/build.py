"""74HC194 4-bit bidirectional universal shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['MR', 'DSR', 'D0', 'D1', 'D2', 'D3', 'DSL', 'GND', 'S0', 'S1', 'CP', 'Q3', 'Q2', 'Q1', 'Q0', 'VCC'], 'CD74HC194', 'TI', wide=False)
kit.export()
