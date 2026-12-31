"""onsemi BC558 (BC556BTA/D rev 3), TO-92-3. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['C', 'B', 'E'], 'BC558')
kit.export()
