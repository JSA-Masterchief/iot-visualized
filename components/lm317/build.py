"""LM317 adjustable linear regulator, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['ADJ', 'OUT', 'IN'], 'LM317')
kit.export()
