"""TLV2372 dual rail-to-rail op amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'IN1N', 'IN1P', 'GND', 'IN2P', 'IN2N', 'OUT2', 'VDD'], 'TLV2372', 'Dual rail-to-rail op amp', wide=False)
kit.export()
