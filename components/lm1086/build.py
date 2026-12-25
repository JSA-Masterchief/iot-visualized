"""LM1086 1.5 A low-dropout regulator (TO-220), TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['ADJ_GND', 'VOUT', 'VIN'], 'LM1086', pitch=2.54)
kit.export()
