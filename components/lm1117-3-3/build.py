"""LM1117 3.3 V fixed linear regulator, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['GND', 'VOUT', 'VIN'], 'LM1117')
kit.export()
