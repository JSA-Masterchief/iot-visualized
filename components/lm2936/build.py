"""LM2936 5 V low-dropout regulator (TO-92), TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['OUT', 'GND', 'IN'], 'LM2936')
kit.export()
