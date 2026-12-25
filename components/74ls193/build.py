"""74LS193 4-bit up/down binary counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B', 'QB', 'QA', 'DOWN', 'UP', 'QC', 'QD', 'GND', 'D', 'C', 'LOAD', 'CO', 'BO', 'CLR', 'A', 'VCC'], 'SN74LS193', 'TI', wide=False)
kit.export()
