"""LM35 precision temperature sensor, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['VS', 'VOUT', 'GND'], 'LM35')
kit.export()
