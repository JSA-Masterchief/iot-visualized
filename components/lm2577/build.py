"""LM2577 boost and flyback switching regulator, TO-220. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
import kit, fam
kit.start()
fam.to220(['COMP', 'FB', 'GND', 'SWITCH', 'VIN'], 'LM2577', pitch=1.7)
kit.export()
