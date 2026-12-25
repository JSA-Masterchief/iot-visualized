"""LM2675 buck switching regulator, DIP-8. Units: mm. Pitch and row spacing from KiCad DIP-8 W7.62mm footprint."""
import kit, fam
kit.start()
fam.dip(['CB', 'NC2', 'NC3', 'FB', 'ON_OFF', 'GND', 'VIN', 'VSW'], 'LM2675', 'LM2675 buck', wide=False)
kit.export()
