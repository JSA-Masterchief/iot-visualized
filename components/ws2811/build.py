"""WS2811 3-channel LED driver (DIP-8), DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUTR', 'OUTG', 'OUTB', 'GND', 'DOUT', 'DIN', 'SET', 'VDD'], 'WS2811', '', wide=False)
kit.export()
