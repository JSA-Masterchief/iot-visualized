"""onsemi BC636 PNP epitaxial silicon transistor, TO-92 (BC636/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'BC636')
kit.export()
