"""ON Semiconductor 2N5401 PNP high-voltage, TO-92 (CASE 29, STYLE 1). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right with the flat face toward you."""
import kit, fam
kit.start()
fam.to92(['E', 'B', 'C'], '2N5401')
kit.export()
