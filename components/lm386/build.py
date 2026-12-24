"""LM386 audio amplifier, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['GAIN1', 'INM', 'INP', 'GND', 'VOUT', 'VS', 'BYP', 'GAIN8'], 'LM386N-1', 'TI', wide=False)
kit.export()
