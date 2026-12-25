"""CD4023B triple 3-input NAND gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'B', 'D', 'E', 'F', 'K', 'VSS', 'C', 'J', 'L', 'I', 'H', 'G', 'VDD'], 'CD4023B', 'TI CD4011B, CD4012B, CD4023B', wide=False)
kit.export()
