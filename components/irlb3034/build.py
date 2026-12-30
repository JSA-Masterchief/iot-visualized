"""Infineon IRLB3034PbF logic-level HEXFET, TO-220AB (PD-97363). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRLB3034')
kit.export()
