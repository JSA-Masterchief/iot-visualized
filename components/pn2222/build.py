"""onsemi PN2222 general purpose NPN transistor, TO-92 (PN2222/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], 'PN2222')
kit.export()
