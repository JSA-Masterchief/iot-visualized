"""LM331 voltage-to-frequency converter, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['IOUT', 'IREF', 'FOUT', 'GND', 'RC', 'THRESH', 'COMPIN', 'VS'], 'LM331', 'Voltage-to-frequency converter', wide=False)
kit.export()
