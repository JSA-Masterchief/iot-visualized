"""onsemi SS8050 NPN general purpose transistor, TO-92 CASE 135AR (SS8050/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], 'SS8050')
kit.export()
