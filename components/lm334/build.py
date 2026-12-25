"""LM334 adjustable current source, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['VPLUS', 'SET', 'VMINUS'], 'LM334')
kit.export()
