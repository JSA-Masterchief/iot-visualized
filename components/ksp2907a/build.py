"""onsemi KSP2907A PNP general purpose transistor, TO-92 (KSP2907A/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'KSP2907A')
kit.export()
