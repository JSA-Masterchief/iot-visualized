"""LM317L adjustable regulator (100 mA, TO-92), TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['INPUT', 'OUTPUT', 'ADJ'], 'LM317L')
kit.export()
