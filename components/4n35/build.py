"""4N35 optocoupler, DIP-6. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['A', 'C', 'NC', 'E', 'COL', 'B'], '4N35', 'Vishay', wide=False)
kit.export()
