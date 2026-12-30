"""Vishay IRF740 N-channel power MOSFET, TO-220AB (document 91054). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRF740')
kit.export()
