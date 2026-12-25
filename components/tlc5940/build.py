"""TLC5940 16-channel LED driver, DIP-28. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6', 'OUT7', 'OUT8', 'OUT9', 'OUT10', 'OUT11', 'OUT12', 'OUT13', 'OUT14', 'OUT15', 'XERR', 'SOUT', 'GSCLK', 'DCPRG', 'IREF', 'VCC', 'GND', 'BLANK', 'XLAT', 'SCLK', 'SIN', 'VPRG', 'OUT0'], 'TLC5940', '16-channel LED driver', wide=False)
kit.export()
