"""onsemi BC550C (BC550C/D rev 2), TO-92 case 29 style 17. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['C', 'B', 'E'], 'BC550C')
kit.export()
