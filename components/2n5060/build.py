"""ON Semiconductor 2N5060 sensitive-gate SCR, TO-92 (CASE 29, STYLE 10). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right with the flat face toward you."""
import kit, fam
kit.start()
fam.to92(['K', 'G', 'A'], '2N5060')
kit.export()
