"""onsemi MOC3023M triac driver optocoupler, 6-pin DIP, 400 V peak (MOC3023M/D Rev 3). Package geometry: KiCad Package_DIP DIP-6_W7.62mm (2.54 mm pitch, rows 7.62 mm apart). Pins 1 to 3 on the left (top to bottom), 4 to 6 on the right (bottom to top), as in the datasheet's pin numbering. Body size approximate."""
import kit, fam
kit.start()
fam.dip(['A', 'K', 'NC', 'MT4', 'DNC', 'MT6'], 'MOC3023', "", wide=False)
kit.export()
