"""LM7812 12 V fixed regulator, TO-220 (LM340 / LM7805 family datasheet). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['INPUT', 'GND', 'OUTPUT'], 'LM7812')
kit.export()
