"""74HCT163 4-bit synchronous binary counter, synchronous clear (DIP-16), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['MR', 'CP', 'P0', 'P1', 'P2', 'P3', 'PE', 'GND', 'SPE', 'TE', 'Q3', 'Q2', 'Q1', 'Q0', 'TC', 'VCC'], '74HCT163', 'TI CD74HCT163', wide=False)
kit.export()
