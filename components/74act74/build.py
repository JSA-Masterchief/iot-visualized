"""SN74ACT74 dual D flip-flop with clear and preset, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR1', 'D1', 'CLK1', 'PRE1', 'Q1', 'QN1', 'GND', 'QN2', 'Q2', 'PRE2', 'CLK2', 'D2', 'CLR2', 'VCC'], 'SN74ACT74', 'TI SN74ACT74', wide=False)
kit.export()
