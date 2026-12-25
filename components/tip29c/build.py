"""STMicroelectronics TIP29A / TIP29C NPN, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'TIP29C')
kit.export()
