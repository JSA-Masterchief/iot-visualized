"""74HC191 4-bit binary up/down counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['DATA_B', 'QB', 'QA', 'CTEN', 'DU', 'QC', 'QD', 'GND', 'DATA_D', 'DATA_C', 'LOAD', 'MAXMIN', 'RCO', 'CLK', 'DATA_A', 'VCC'], '74HC191', 'TI', wide=False)
kit.export()
