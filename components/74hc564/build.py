"""74HC564 octal D flip-flop, inverting 3-state outputs, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE', 'D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'GND', 'CP', 'QN7', 'QN6', 'QN5', 'QN4', 'QN3', 'QN2', 'QN1', 'QN0', 'VCC'], 'CD74HC564', 'TI CD74HC564', wide=False)
kit.export()
