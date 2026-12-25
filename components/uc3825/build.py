"""UC3825 high-speed PWM controller, DIP-16. Units: mm. Pitch and row spacing from KiCad DIP-16 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['INV', 'NI', 'EA_OUT', 'CLOCK', 'RT', 'CT', 'RAMP', 'SOFT_START', 'ILIM_SD', 'GND', 'OUT_A', 'PWR_GND', 'VC', 'OUT_B', 'VCC', 'VREF'], 'UC3825', 'UC3825 PWM', wide=False)
kit.export()
