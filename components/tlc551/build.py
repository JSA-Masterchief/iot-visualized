"""TLC551 CMOS timer, DIP-8. Units: mm. Pitch and row spacing from KiCad DIP-8 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['GND', 'TRIG', 'OUT', 'RESET', 'CONT', 'THRES', 'DISCH', 'VDD'], 'TLC551', 'TLC551 CMOS timer', wide=False)
kit.export()
