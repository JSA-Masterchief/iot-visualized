"""LP2951 regulator with error flag and shutdown (DIP-8), DIP-8. Units: mm. Pitch and row spacing from KiCad DIP-8 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['OUTPUT', 'SENSE', 'SHUTDOWN', 'GND', 'ERROR', 'VTAP', 'FEEDBACK', 'INPUT'], 'LP2951', 'LP2951', wide=False)
kit.export()
