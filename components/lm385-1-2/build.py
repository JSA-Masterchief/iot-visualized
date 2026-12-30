"""LM385-1.2 reference, TO-92 (LP). Units: mm. Lead pitch from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['ANODE', 'CATHODE', 'NC'], 'LM385-1.2')
kit.export()
