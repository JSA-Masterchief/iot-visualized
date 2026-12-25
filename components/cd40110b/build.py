"""CD40110B decade up-down counter with 7-segment driver, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SEG_A', 'SEG_G', 'SEG_F', 'TOGGLE_EN', 'RESET', 'LATCH_EN', 'CLK_DN', 'VSS', 'CLK_UP', 'CARRY', 'BORROW', 'SEG_E', 'SEG_D', 'SEG_C', 'SEG_B', 'VDD'], 'CD40110B', 'TI CD40110B', wide=False)
kit.export()
