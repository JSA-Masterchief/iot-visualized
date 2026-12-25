"""74LS280 9-bit odd/even parity generator/checker, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['G', 'H', 'NC', 'I', 'EVEN', 'ODD', 'GND', 'A', 'B', 'C', 'D', 'E', 'F', 'VCC'], 'SN74LS280', 'TI', wide=False)
kit.export()
