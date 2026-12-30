"""23K256 SPI SRAM, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'SO', 'NC', 'VSS', 'SI', 'SCK', 'HOLD', 'VCC'], '23K256', '-I/P', wide=False)
kit.export()
