"""74LS42 BCD to decimal decoder, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Y0', 'Y1', 'Y2', 'Y3', 'Y4', 'Y5', 'Y6', 'GND', 'Y7', 'Y8', 'Y9', 'D', 'C', 'B', 'A', 'VCC'], 'SN74LS42', 'TI', wide=False)
kit.export()
