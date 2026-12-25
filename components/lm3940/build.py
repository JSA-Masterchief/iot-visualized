"""LM3940-3.3 1 A regulator, TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['IN', 'GND', 'OUT'], 'LM3940-3.3', pitch=2.54)
kit.export()
