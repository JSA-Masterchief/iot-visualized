"""74HC670 4x4 register file (16-bit, 3-state), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D1', 'D2', 'D3', 'RA1', 'RA0', 'Q3', 'Q2', 'GND', 'Q1', 'Q0', 'RE', 'WE', 'WA1', 'WA0', 'D0', 'VCC'], 'CD74HC670', 'TI CD74HC670', wide=False)
kit.export()
