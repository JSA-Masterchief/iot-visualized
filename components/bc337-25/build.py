"""onsemi BC337-25 (BC337/D rev 8), TO-92 case 29 style 17. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['C', 'B', 'E'], 'BC337-25')
kit.export()
