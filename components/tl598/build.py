"""TL598 PWM control circuit, DIP-16. Units: mm. Pitch and row spacing from KiCad DIP-16 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['1IN_P', '1IN_N', 'FEEDBACK', 'DTC', 'CT', 'RT', 'SIGNAL_GND', 'OUT1', 'OUT2', 'POWER_GND', 'VC', 'VCC', 'OUTPUT_CTRL', 'REF', '2IN_N', '2IN_P'], 'TL598', 'TL598 PWM', wide=False)
kit.export()
