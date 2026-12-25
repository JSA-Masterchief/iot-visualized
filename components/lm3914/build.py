"""LM3914 dot/bar LED driver, DIP-18. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['LED1', 'VM', 'VP', 'DIV_LOW', 'SIG_IN', 'DIV_HIGH', 'REF_OUT', 'REF_ADJ', 'MODE', 'LED10', 'LED9', 'LED8', 'LED7', 'LED6', 'LED5', 'LED4', 'LED3', 'LED2'], 'LM3914', 'Dot/bar LED driver', wide=False)
kit.export()
