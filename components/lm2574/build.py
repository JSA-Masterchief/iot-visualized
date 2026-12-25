"""LM2574 buck switching regulator, DIP-8. Units: mm. Pitch and row spacing from KiCad DIP-8 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['FB', 'SIG_GND', 'ON_OFF', 'PWR_GND', 'VIN', 'NC6', 'OUTPUT', 'NC8'], 'LM2574', 'LM2574 buck', wide=False)
kit.export()
