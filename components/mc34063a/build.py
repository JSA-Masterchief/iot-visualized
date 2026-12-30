"""MC34063A DC-DC converter controller (DIP-8), DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['SWC', 'SWE', 'CT', 'GND', 'CINV', 'VCC', 'IPK', 'DRVC'], 'MC34063A', '', wide=False)
kit.export()
