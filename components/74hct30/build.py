"""74HCT30 8-input NAND gate (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'B', 'C', 'D', 'E', 'F', 'GND', 'Y', 'NC9', 'NC10', 'G', 'H', 'NC13', 'VCC'], '74HCT30', 'TI CD74HCT30', wide=False)
kit.export()
