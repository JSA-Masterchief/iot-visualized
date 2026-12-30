"""LM2575-5 5 V 1 A buck regulator (TO-220-5), TO-220-5 vertical. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
import kit, fam
kit.start()
fam.to220(['VIN', 'OUT', 'GND', 'FB', 'ON_OFF'], 'LM2575-5', pitch=1.7)
kit.export()
