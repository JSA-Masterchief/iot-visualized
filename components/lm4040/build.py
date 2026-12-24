"""LM4040 precision shunt voltage reference, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['NC', 'CATHODE', 'ANODE'], 'LM4040')
kit.export()
