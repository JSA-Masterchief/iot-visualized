"""LM2903 dual comparator, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'IN1M', 'IN1P', 'GND', 'IN2P', 'IN2M', 'OUT2', 'VCC'], 'LM2903', 'TI', wide=False)
kit.export()
