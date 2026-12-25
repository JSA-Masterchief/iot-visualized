"""CD4022B octal Johnson counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['D1', 'D0', 'D2', 'D5', 'D6', 'NC_6', 'D3', 'VSS', 'NC_9', 'D7', 'D4', 'CO', 'INH', 'CLK', 'RST', 'VDD'], 'CD4022B', 'TI CD4017B, CD4022B', wide=False)
kit.export()
