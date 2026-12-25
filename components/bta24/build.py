"""STMicroelectronics BTA24 / BTB24 / T25 triac, TO-220AB (A1, A2, G). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['A1', 'A2', 'G'], 'BTA24')
kit.export()
