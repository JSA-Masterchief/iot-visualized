"""CD74AC109 dual JK flip-flop with set and clear, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR1', 'J1', 'K1', 'CLK1', 'PRE1', 'Q1', 'QN1', 'GND', 'QN2', 'Q2', 'PRE2', 'CLK2', 'K2', 'J2', 'CLR2', 'VCC'], 'CD74AC109', 'TI CD74AC109', wide=False)
kit.export()
