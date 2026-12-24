"""IRLZ44N logic-level N-channel MOSFET, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRLZ44N')
kit.export()
