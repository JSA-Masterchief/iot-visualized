"""74LS194A 4-bit bidirectional universal shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', 'SRSER', 'A', 'B', 'C', 'D', 'SLSER', 'GND', 'S0', 'S1', 'CLK', 'QD', 'QC', 'QB', 'QA', 'VCC'], 'SN74LS194A', 'TI', wide=False)
kit.export()
