"""SG3524 regulating PWM controller, DIP-16. Units: mm. Pitch and row spacing from KiCad DIP-16 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['IN_N', 'IN_P', 'OSC_OUT', 'CL_P', 'CL_N', 'RT', 'CT', 'GND', 'COMP', 'SHUTDOWN', 'EMIT1', 'COL1', 'COL2', 'EMIT2', 'VCC', 'REF_OUT'], 'SG3524', 'SG3524 PWM', wide=False)
kit.export()
