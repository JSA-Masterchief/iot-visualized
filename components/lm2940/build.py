"""LM2940 low-dropout 5 V regulator, TO-220. Units: mm. Outline and lead pitch from KiCad's TO-220 footprints."""
import kit, fam
kit.start()
fam.to220(['IN', 'GND', 'OUT'], 'LM2940')
kit.export()
