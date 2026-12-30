"""Vishay 4N25 / 4N26 / 4N27 / 4N28 optocoupler with phototransistor output, DIP-6 (Rev A4, 1999). Package geometry: KiCad Package_DIP DIP-6_W7.62mm (2.54 mm pitch, rows 7.62 mm apart). Pins 1 to 3 on the left (top to bottom), 4 to 6 on the right (bottom to top), as in the datasheet's pin numbering. Body size approximate."""
import kit, fam
kit.start()
fam.dip(['A', 'K', 'NC', 'E', 'CL', 'B'], '4N26', "", wide=False)
kit.export()
