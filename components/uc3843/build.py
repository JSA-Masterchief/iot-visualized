"""UC3843 current-mode PWM controller, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['COMP', 'VFB', 'ISENSE', 'RT_CT', 'GND', 'OUT', 'VCC', 'VREF'], 'UC3843', 'Current-mode PWM controller', wide=False)
kit.export()
