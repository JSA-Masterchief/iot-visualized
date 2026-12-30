"""LM79L12 -12 V fixed 100 mA negative regulator, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['GND', 'IN', 'OUT'], 'LM79L12')
kit.export()
