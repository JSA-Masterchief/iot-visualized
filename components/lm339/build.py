"""LM339 quad comparator, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'OUT2', 'VCC', 'IN2M', 'IN2P', 'IN1M', 'IN1P', 'IN3M', 'IN3P', 'IN4M', 'IN4P', 'GND', 'OUT4', 'OUT3'], 'LM339', 'TI', wide=False)
kit.export()
