"""UC3845 current-mode PWM controller, DIP-8. Units: mm. Pitch and row spacing from KiCad DIP-8 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['COMP', 'VFB', 'ISENSE', 'RT_CT', 'GND', 'OUTPUT', 'VCC', 'VREF'], 'UC3845', 'UC3845 PWM', wide=False)
kit.export()
