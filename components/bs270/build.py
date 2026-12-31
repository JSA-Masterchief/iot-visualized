"""onsemi BS270 (BS270/D rev 4), TO-92 case 135AR / 135AN. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['D', 'G', 'S'], 'BS270')
kit.export()
