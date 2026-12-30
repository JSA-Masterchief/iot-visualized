"""LM319 high-speed dual comparator, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['NC1', 'NC2', 'GND1', 'INP1', 'INN1', 'VNEG', 'OUT2', 'GND2', 'INP2', 'INN2', 'VPOS', 'OUT1', 'NC3', 'NC4'], 'LM319', 'Dual comparator (LM319)', wide=False)
kit.export()
