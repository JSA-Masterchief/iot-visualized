"""CD4541B programmable timer (RC oscillator, 2^N divider), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['RTC', 'CTC', 'RS', 'NC_4', 'AUTO_RESET', 'MASTER_RESET', 'VSS', 'OUTPUT', 'QSEL', 'MODE', 'NC_11', 'A', 'B', 'VDD'], 'CD4541B', 'TI CD4541B', wide=False)
kit.export()
