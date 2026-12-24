"""LM2937 500 mA low-dropout regulator, TO-220 (5 V fixed version modeled). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['INPUT', 'GND', 'OUTPUT'], 'LM2937')
kit.export()
