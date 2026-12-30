"""MAX7219 8-digit LED display driver (DIP-24), DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['DIN', 'DIG0', 'DIG4', 'GND_A', 'DIG6', 'DIG2', 'DIG3', 'DIG7', 'GND_B', 'DIG5', 'DIG1', 'LOAD', 'CLK', 'SEGA', 'SEGF', 'SEGB', 'SEGG', 'ISET', 'VPLUS', 'SEGC', 'SEGE', 'SEGDP', 'SEGD', 'DOUT'], 'MAX7219', '', wide=False)
kit.export()
