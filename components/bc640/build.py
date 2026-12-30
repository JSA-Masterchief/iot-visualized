"""onsemi BC640-016G PNP high-current transistor, TO-92 (BC640/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'BC640')
kit.export()
