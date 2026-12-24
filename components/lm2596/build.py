"""LM2596 buck regulator, TO-220. Units: mm. Outline and lead pitch from KiCad's TO-220 footprints."""
import kit, fam
kit.start()
fam.to220(['VIN', 'OUT', 'GND', 'FB', 'ON_OFF'], 'LM2596')
kit.export()
