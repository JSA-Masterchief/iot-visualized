"""SN74ACT563 octal D-type transparent latch, inverting 3-state outputs, DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OE', '1D', '2D', '3D', '4D', '5D', '6D', '7D', '8D', 'GND', 'LE', '8QN', '7QN', '6QN', '5QN', '4QN', '3QN', '2QN', '1QN', 'VCC'], 'SN74ACT563', 'TI SN74ACT563', wide=False)
kit.export()
