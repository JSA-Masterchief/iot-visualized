"""LM4041 1.225 V precision shunt reference, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['NC', 'CATHODE', 'ANODE'], 'LM4041')
kit.export()
