"""Infineon IRF4905PbF P-channel HEXFET, TO-220AB (rev 2.2). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRF4905')
kit.export()
