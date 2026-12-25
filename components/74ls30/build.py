"""74LS30 8-input NAND gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'B', 'C', 'D', 'E', 'F', 'GND', 'Y', 'NC1', 'NC2', 'G', 'H', 'NC3', 'VCC'], 'SN74LS30', 'TI', wide=False)
kit.export()
