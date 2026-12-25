"""LP2950 low-dropout regulator (TO-92), TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['OUTPUT', 'GND', 'INPUT'], 'LP2950')
kit.export()
