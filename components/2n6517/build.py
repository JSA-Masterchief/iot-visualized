"""onsemi 2N6517 NPN epitaxial silicon transistor, TO-92 (2N6517/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], '2N6517')
kit.export()
