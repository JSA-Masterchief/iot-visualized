"""2N7000 N-channel MOSFET, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['S', 'G', 'D'], '2N7000')
kit.export()
