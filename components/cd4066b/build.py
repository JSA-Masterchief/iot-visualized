"""CD4066B quad bilateral switch, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SA_IO', 'SA_OUT', 'SB_OUT', 'SB_IO', 'CB', 'CC', 'VSS', 'SC_IO', 'SC_OUT', 'SD_OUT', 'SD_IO', 'CD', 'CA', 'VDD'], 'CD4066B', 'TI', wide=False)
kit.export()
