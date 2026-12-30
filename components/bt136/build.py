"""NXP / WeEn BT136-600E 4Q triac, SOT78 (TO-220AB), pins T1, T2, G. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['T1', 'T2', 'G'], 'BT136')
kit.export()
