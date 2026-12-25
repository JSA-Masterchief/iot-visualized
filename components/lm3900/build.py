"""LM3900 quad Norton amplifier, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['IN1P', 'IN2P', 'IN2M', 'OUT2', 'OUT1', 'IN1M', 'GND', 'IN3M', 'OUT3', 'OUT4', 'IN4M', 'IN4P', 'IN3P', 'VCC'], 'LM3900', 'TI', wide=False)
kit.export()
