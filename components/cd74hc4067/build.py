"""CD74HC4067 16-channel multiplexer, DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 15.24 mm apart)."""
import kit, fam
kit.start()
fam.dip(['COM', 'I7', 'I6', 'I5', 'I4', 'I3', 'I2', 'I1', 'I0', 'S0', 'S1', 'GND', 'S3', 'S2', 'E', 'I15', 'I14', 'I13', 'I12', 'I11', 'I10', 'I9', 'I8', 'VCC'], 'CD74HC4067', 'TI', wide=True)
kit.export()
