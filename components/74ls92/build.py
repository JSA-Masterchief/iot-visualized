"""74LS92 divide-by-twelve counter, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CKB', 'NC1', 'NC2', 'NC3', 'VCC', 'R01', 'R02', 'QD', 'QC', 'GND', 'QB', 'QA', 'NC4', 'CKA'], 'SN74LS92', 'TI', wide=False)
kit.export()
