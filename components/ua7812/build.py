"""UA7812 12 V regulator (TO-220), TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical."""
import kit, fam
kit.start()
fam.to220(['INPUT', 'COMMON', 'OUTPUT'], 'UA7812', pitch=2.54)
kit.export()
