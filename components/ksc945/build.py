"""onsemi / Fairchild KSC945 NPN transistor, TO-92 (KSC945/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'KSC945')
kit.export()
