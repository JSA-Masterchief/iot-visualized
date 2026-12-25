"""74LS93 4-bit binary counter, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CKB', 'R0_1', 'R0_2', 'NC1', 'VCC', 'NC2', 'NC3', 'QC', 'QB', 'GND', 'QD', 'QA', 'NC4', 'CKA'], 'SN74LS93', 'TI', wide=False)
kit.export()
