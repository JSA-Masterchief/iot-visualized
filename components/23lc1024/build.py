"""23LC1024 SPI SRAM, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CS', 'SO', 'SIO2', 'VSS', 'SI', 'SCK', 'HOLD', 'VCC'], '23LC1024', '-I/P', wide=False)
kit.export()
