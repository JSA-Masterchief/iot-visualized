"""onsemi KSC1815 NPN epitaxial silicon transistor, TO-92 (KSC1815/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'C', 'B'], 'KSC1815')
kit.export()
