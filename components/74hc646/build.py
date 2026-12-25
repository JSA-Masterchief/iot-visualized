"""74HC646 octal bus transceiver and register, 3-state, DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLKAB', 'SAB', 'DIR', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'GND', 'B8', 'B7', 'B6', 'B5', 'B4', 'B3', 'B2', 'B1', 'OE', 'SBA', 'CLKBA', 'VCC'], 'SN74HC646', 'TI SN74HC646', wide=False)
kit.export()
