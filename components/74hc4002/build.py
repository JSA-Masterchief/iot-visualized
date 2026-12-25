"""74HC4002 dual 4-input NOR gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1Y', '1A', '1B', '1C', '1D', 'NC_6', 'GND', 'NC_8', '2A', '2B', '2C', '2D', '2Y', 'VCC'], '74HC4002', 'TI CD74HC4002', wide=False)
kit.export()
