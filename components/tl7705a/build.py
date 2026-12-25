"""TL7705A supply supervisor, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['REF', 'RESIN', 'CT', 'GND', 'RESET_N', 'RESET', 'SENSE', 'VCC'], 'TL7705A', 'Supply supervisor', wide=False)
kit.export()
