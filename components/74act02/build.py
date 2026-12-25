"""CD74ACT02 quad 2-input NOR gate, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['Y1', 'A1', 'B1', 'Y2', 'A2', 'B2', 'GND', 'A3', 'B3', 'Y3', 'A4', 'B4', 'Y4', 'VCC'], 'CD74ACT02', 'TI CD74ACT02', wide=False)
kit.export()
