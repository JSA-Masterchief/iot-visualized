"""TLC5916 / TLC5917 8-channel constant-current LED sink drivers Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['GND', 'SDI', 'CLK', 'LE', 'OUT0', 'OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6', 'OUT7', 'OE', 'SDO', 'REXT', 'VDD'], 'TLC5917', 'TI', wide=False)
kit.export()
