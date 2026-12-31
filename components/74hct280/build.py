"""74HCT280 9-bit odd/even parity generator/checker (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['I6', 'I7', 'NC3', 'I8', 'SE', 'SO', 'GND', 'I0', 'I1', 'I2', 'I3', 'I4', 'I5', 'VCC'], '74HCT280', 'TI CD74HCT280', wide=False)
kit.export()
