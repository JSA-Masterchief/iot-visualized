"""TPIC6A595 power shift register (PDIP NE package) Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['DRAIN2', 'DRAIN3', 'SRCLR', 'G', 'PGND_1', 'PGND_2', 'RCK', 'SRCK', 'DRAIN4', 'DRAIN5', 'DRAIN6', 'DRAIN7', 'SEROUT', 'LGND', 'PGND_3', 'PGND_4', 'VCC', 'SERIN', 'DRAIN0', 'DRAIN1'], 'TPIC6A595N', 'TI', wide=False)
kit.export()
