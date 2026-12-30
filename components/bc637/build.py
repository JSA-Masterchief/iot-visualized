"""onsemi BC637 / BC639 high-current NPN transistor, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'BC637')
kit.export()
