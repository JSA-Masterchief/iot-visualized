"""LM1875 20 W audio power amplifier, TO-220-5. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
import kit, fam
kit.start()
fam.to220(['INP', 'INN', 'VEE', 'OUT', 'VCC'], 'LM1875', pitch=1.7)
kit.export()
