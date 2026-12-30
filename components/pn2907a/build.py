"""onsemi PN2907A general purpose PNP transistor, TO-92 CASE 29 STYLE 1 (PN2907A/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], 'PN2907A')
kit.export()
