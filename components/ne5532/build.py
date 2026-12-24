"""NE5532 dual low-noise op-amp, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['OUT1', 'IN1M', 'IN1P', 'VCCM', 'IN2P', 'IN2M', 'OUT2', 'VCCP'], 'NE5532P', 'TI', wide=False)
kit.export()
