"""TL084 quad JFET op-amp, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'IN1M', 'IN1P', 'VCCP', 'IN2P', 'IN2M', 'OUT2', 'OUT3', 'IN3M', 'IN3P', 'VCCM', 'IN4P', 'IN4M', 'OUT4'], 'TL084', 'TI', wide=False)
kit.export()
