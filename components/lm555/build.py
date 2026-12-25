"""LM555 timer, DIP-8. Units: mm. Pitch and row spacing from KiCad DIP-8 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['GND', 'TRIG', 'OUT', 'RESET', 'CONTROL', 'THRES', 'DISCH', 'VCC'], 'LM555', 'LM555 timer', wide=False)
kit.export()
