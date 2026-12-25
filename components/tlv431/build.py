"""TLV431 adjustable shunt reference, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['CATHODE', 'ANODE', 'REF'], 'TLV431')
kit.export()
