"""74LS191 synchronous up/down binary counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B', 'QB', 'QA', 'CTEN', 'DU', 'QC', 'QD', 'GND', 'D', 'C', 'LOAD', 'MAXMIN', 'RCO', 'CLK', 'A', 'VCC'], 'SN74LS191', 'TI', wide=False)
kit.export()
