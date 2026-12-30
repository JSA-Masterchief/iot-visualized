"""STMicroelectronics BTA08 / BTB08 / T810 / T835 8 A triac, TO-220AB insulated (DocID7472 Rev 10). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['A1', 'A2', 'G'], 'BTA08')
kit.export()
