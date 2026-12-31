"""74HCT20 dual 4-input NAND gate (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', 'NC3', '1C', '1D', '1Y', 'GND', '2Y', '2A', '2B', 'NC11', '2C', '2D', 'VCC'], '74HCT20', 'TI CD74HCT20', wide=False)
kit.export()
