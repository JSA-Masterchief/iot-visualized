"""LM78L08 8 V fixed 100 mA regulator, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['OUT', 'GND', 'IN'], 'LM78L08')
kit.export()
