"""onsemi KSP92 PNP high voltage transistor, TO-92 (KSP92/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], 'KSP92')
kit.export()
