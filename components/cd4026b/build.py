"""CD4026B decade counter with 7-segment decoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLK', 'INH', 'DEI', 'DEO', 'COUT', 'SEG_F', 'SEG_G', 'VSS', 'SEG_D', 'SEG_A', 'SEG_E', 'SEG_B', 'SEG_C', 'SEG_CU', 'RST', 'VDD'], 'CD4026B', 'TI', wide=False)
kit.export()
