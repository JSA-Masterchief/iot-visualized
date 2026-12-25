"""TLC5615 10-bit serial DAC, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['DIN', 'SCLK', 'CS', 'DOUT', 'AGND', 'REFIN', 'OUT', 'VDD'], 'TLC5615', '10-bit serial DAC', wide=False)
kit.export()
