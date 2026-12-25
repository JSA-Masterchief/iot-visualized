"""SN75452B dual peripheral NAND driver. Same datasheet covers the SN7545xB family (AND, NAND, OR, NOR). Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', '1Y', 'GND', '2Y', '2A', '2B', 'VCC'], 'SN75452B', 'TI', wide=False)
kit.export()
