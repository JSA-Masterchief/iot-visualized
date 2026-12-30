"""onsemi KSA1015 PNP epitaxial silicon transistor, TO-92 (KSA1015/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'KSA1015')
kit.export()
