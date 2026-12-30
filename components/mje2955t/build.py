"""onsemi MJE2955T / MJE3055T complementary power transistors, TO-220 (MJE2955T/D). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'MJE2955T')
kit.export()
