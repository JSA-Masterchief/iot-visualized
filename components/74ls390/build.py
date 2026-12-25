"""74LS390 dual decade counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1CKA', '1CLR', '1QA', '1CKB', '1QB', '1QC', '1QD', 'GND', '2QD', '2QC', '2QB', '2CKB', '2QA', '2CLR', '2CKA', 'VCC'], 'SN74LS390', 'TI', wide=False)
kit.export()
