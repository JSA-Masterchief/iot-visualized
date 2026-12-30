"""LM7905 -5 V fixed negative regulator, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['GND', 'IN', 'OUT'], 'LM7905')
kit.export()
