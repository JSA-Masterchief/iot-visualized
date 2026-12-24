"""CD4033B decade counter with 7-segment decoder and ripple blanking, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLK', 'INH', 'RBI', 'RBO', 'COUT', 'SEG_F', 'SEG_G', 'VSS', 'SEG_D', 'SEG_A', 'SEG_E', 'SEG_B', 'SEG_C', 'LT', 'RST', 'VDD'], 'CD4033B', 'TI', wide=False)
kit.export()
