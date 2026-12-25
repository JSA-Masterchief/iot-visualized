"""74LS125A quad tri-state buffer, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['1G', '1A', '1Y', '2G', '2A', '2Y', 'GND', '3Y', '3A', '3G', '4Y', '4A', '4G', 'VCC'], 'SN74LS125A', 'TI', wide=False)
kit.export()
