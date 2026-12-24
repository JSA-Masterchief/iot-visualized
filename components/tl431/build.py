"""TL431 programmable shunt reference, TO-92 (LP) package. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['CATHODE', 'ANODE', 'REF'], 'TL431')
kit.export()
