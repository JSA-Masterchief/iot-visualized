"""74HCT10 triple 3-input NAND gate (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', '2A', '2B', '2C', '2Y', 'GND', '3Y', '3A', '3B', '3C', '1Y', '1C', 'VCC'], '74HCT10', 'TI CD74HCT10', wide=False)
kit.export()
