"""onsemi KSP2222A NPN general-purpose amplifier, TO-92 (KS910/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], 'KSP2222A')
kit.export()
