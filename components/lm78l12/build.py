"""LM78L12 12 V regulator (TO-92), TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['VOUT', 'GND', 'VIN'], 'LM78L')
kit.export()
