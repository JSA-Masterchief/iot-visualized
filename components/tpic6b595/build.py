"""TPIC6B595 power shift register, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['NC1', 'VCC', 'SERIN', 'DRAIN0', 'DRAIN1', 'DRAIN2', 'DRAIN3', 'SRCLR', 'G', 'GND10', 'GND11', 'RCK', 'SRCK', 'DRAIN4', 'DRAIN5', 'DRAIN6', 'DRAIN7', 'SEROUT', 'GND19', 'NC20'], 'TPIC6B595N', 'TI', wide=False)
kit.export()
