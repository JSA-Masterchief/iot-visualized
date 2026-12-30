"""MIC2981 8-channel high-side source driver, DIP-18. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['IN1', 'IN2', 'IN3', 'IN4', 'IN5', 'IN6', 'IN7', 'IN8', 'VS', 'GND', 'OUT8', 'OUT7', 'OUT6', 'OUT5', 'OUT4', 'OUT3', 'OUT2', 'OUT1'], 'MIC2981', '8-channel source driver (MIC2981)', wide=False)
kit.export()
