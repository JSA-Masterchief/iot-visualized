"""74LS148 8-line to 3-line priority encoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['I4', 'I5', 'I6', 'I7', 'EI', 'A2', 'A1', 'GND', 'A0', 'I0', 'I1', 'I2', 'I3', 'GS', 'EO', 'VCC'], 'SN74LS148', 'TI', wide=False)
kit.export()
