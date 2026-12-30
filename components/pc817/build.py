"""Sharp PC817 (DIP 4-pin) phototransistor optocoupler. Units: mm. Package geometry: KiCad Package_DIP DIP-4_W7.62mm (2.54 mm pitch, rows 7.62 mm apart).
Pins 1 and 2 on the left (top to bottom), 3 and 4 on the right (bottom to top)."""
import kit, fam
kit.start()
fam.dip(['A', 'K', 'E', 'C'], 'PC817', "", wide=False)
kit.export()
