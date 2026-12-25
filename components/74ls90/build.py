"""74LS90 decade counter, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CKB', 'R0_1', 'R0_2', 'NC1', 'VCC', 'R9_1', 'R9_2', 'QC', 'QB', 'GND', 'QD', 'QA', 'NC2', 'CKA'], 'SN74LS90', 'TI', wide=False)
kit.export()
