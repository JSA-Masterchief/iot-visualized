"""LM79L05 -5 V regulator (TO-92), TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['GND', 'VIN', 'VOUT'], 'LM79L')
kit.export()
