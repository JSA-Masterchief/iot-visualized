"""74LS47 BCD to 7-segment decoder/driver, open collector, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B', 'C', 'LT', 'BIRBO', 'RBI', 'D', 'A', 'GND', 'SEGE', 'SEGD', 'SEGC', 'SEGB', 'SEGA', 'SEGG', 'SEGF', 'VCC'], 'SN74LS47', 'TI', wide=False)
kit.export()
