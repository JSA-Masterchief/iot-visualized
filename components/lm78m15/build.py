"""LM78M15 15 V fixed positive regulator, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['IN', 'GND', 'OUT'], 'LM78M15')
kit.export()
