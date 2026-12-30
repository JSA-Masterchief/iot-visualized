"""TM1637 LED driver and key scan (DIP-20), DIP-20. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['GND', 'SEG1', 'SEG2', 'SEG3', 'SEG4', 'SEG5', 'SEG6', 'SEG7', 'SEG8', 'GRID6', 'GRID5', 'GRID4', 'GRID3', 'GRID2', 'GRID1', 'VDD', 'DIO', 'CLK', 'K1', 'K2'], 'TM1637', '', wide=False)
kit.export()
