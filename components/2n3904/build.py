"""2N3904 NPN transistor, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(["E", "B", "C"], "3904")
kit.export()
