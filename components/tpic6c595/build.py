"""TPIC6C595 power shift register (D, PW, or N package) Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VCC', 'SERIN', 'DRAIN0', 'DRAIN1', 'DRAIN2', 'DRAIN3', 'CLR', 'G', 'SEROUT', 'RCK', 'DRAIN4', 'DRAIN5', 'DRAIN6', 'DRAIN7', 'SRCK', 'GND'], 'TPIC6C595', 'TI', wide=False)
kit.export()
