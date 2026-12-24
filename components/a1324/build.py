"""Allegro A1324 linear Hall-effect sensor, UA (TO-92 style) package. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['VCC', 'GND', 'VOUT'], '1324')
kit.export()
