"""STMicroelectronics BD909/911 and BD910/912 PNP, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'BD912')
kit.export()
