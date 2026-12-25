"""LM338 adjustable regulator (5 A, TO-220), TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['ADJ', 'VOUT', 'VIN'], 'LM338', pitch=2.54)
kit.export()
