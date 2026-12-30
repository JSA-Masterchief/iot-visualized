"""TDA2003 10 W car radio audio amplifier, TO-220-5 stand-in for Pentawatt. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
import kit, fam
kit.start()
fam.to220(['INP', 'INN', 'GND', 'OUT', 'VS'], 'TDA2003', pitch=1.7)
kit.export()
