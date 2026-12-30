"""LM4871 1.5 W audio power amplifier, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SHUTDOWN', 'BYPASS', 'INP', 'INN', 'VO1', 'VDD', 'GND', 'VO2'], 'LM4871', 'Audio power amp (LM4871)', wide=False)
kit.export()
