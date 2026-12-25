"""LM1084-5.0 low-dropout regulator, TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['ADJ_GND', 'OUT', 'IN'], 'LM1084-5.0', pitch=2.54)
kit.export()
