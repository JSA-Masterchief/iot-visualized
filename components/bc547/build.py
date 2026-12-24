"""BC547 NPN transistor, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['C', 'B', 'E'], 'BC547')
kit.export()
