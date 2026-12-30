"""ULN2803A 8-channel Darlington driver array, DIP-18. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'GND', 'COM', 'C8', 'C7', 'C6', 'C5', 'C4', 'C3', 'C2', 'C1'], 'ULN2803A', '8-channel Darlington driver (ULN2803A)', wide=False)
kit.export()
