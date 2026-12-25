"""TL494 PWM controller, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['IN1P', 'IN1N', 'FEEDBACK', 'DTC', 'CT', 'RT', 'GND', 'C1', 'E1', 'E2', 'C2', 'VCC', 'OUT_CTRL', 'REF', 'IN2N', 'IN2P'], 'TL494', 'PWM power controller', wide=False)
kit.export()
