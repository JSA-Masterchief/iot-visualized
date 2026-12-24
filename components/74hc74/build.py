"""74HC74 dual D flip-flop, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR1', 'D1', 'CLK1', 'PRE1', 'Q1', 'Q1N', 'GND', 'Q2N', 'Q2', 'PRE2', 'CLK2', 'D2', 'CLR2', 'VCC'], '74HC74', 'TI', wide=False)
kit.export()
