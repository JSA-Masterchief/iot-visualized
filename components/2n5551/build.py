"""onsemi 2N5551 (2N5551T/D rev 7), TO-92-3. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], '2N5551')
kit.export()
