"""LM337 negative adjustable regulator, TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['ADJ', 'IN', 'OUT'], 'LM337', pitch=2.54)
kit.export()
