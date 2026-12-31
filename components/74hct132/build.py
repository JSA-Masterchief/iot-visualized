"""74HCT132 quad 2-input NAND gate with Schmitt-trigger inputs (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1A', '1B', '1Y', '2A', '2B', '2Y', 'GND', '3Y', '3A', '3B', '4Y', '4A', '4B', 'VCC'], '74HCT132', 'TI CD74HCT132', wide=False)
kit.export()
