"""LM2576-5.0 step-down switcher, TO-220. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
import kit, fam
kit.start()
fam.to220(['VIN', 'OUTPUT', 'GND', 'FEEDBACK', 'ON_OFF'], 'LM2576-5.0', pitch=1.7)
kit.export()
