"""CD74AC323 8-bit universal shift/storage register with synchronous reset, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['S0', 'OE1', 'OE2', 'IO6', 'IO4', 'IO2', 'IO0', 'Q0', 'MR', 'GND', 'DS0', 'CP', 'IO1', 'IO3', 'IO5', 'IO7', 'Q7', 'DS7', 'S1', 'VCC'], 'CD74AC323', 'TI CD74AC323', wide=False)
kit.export()
