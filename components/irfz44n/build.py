"""Infineon IRFZ44N N-channel MOSFET, TO-220AB. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRFZ44N')
kit.export()
