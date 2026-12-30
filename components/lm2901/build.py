"""LM2901 quad comparator (open collector), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'OUT2', 'VCC', 'IN2N', 'IN2P', 'IN1N', 'IN1P', 'IN3N', 'IN3P', 'IN4N', 'IN4P', 'GND', 'OUT4', 'OUT3'], 'LM2901', 'Quad open-collector comparator (LM2901)', wide=False)
kit.export()
