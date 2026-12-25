"""Fairchild/onsemi FQP30N06L N-channel logic-level MOSFET, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'FQP30N06L')
kit.export()
