"""CD74AC164 8-bit serial-in parallel-out shift register, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'B', 'QA', 'QB', 'QC', 'QD', 'GND', 'CLK', 'CLR', 'QE', 'QF', 'QG', 'QH', 'VCC'], 'CD74AC164', 'TI CD74AC164', wide=False)
kit.export()
