"""TC4420 6 A MOSFET driver (non-inverting), DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['VDD1', 'IN', 'NC_3', 'GND', 'GND2', 'OUT1', 'OUT2', 'VDD2'], 'TC4420', 'Microchip TC4420/TC4429', wide=False)
kit.export()
