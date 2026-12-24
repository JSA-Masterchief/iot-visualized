"""NE556 dual timer, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['DISCH1', 'THRES1', 'CONT1', 'RST1', 'OUT1', 'TRIG1', 'GND', 'TRIG2', 'OUT2', 'RST2', 'CONT2', 'THRES2', 'DISCH2', 'VCC'], 'NE556', 'TI', wide=False)
kit.export()
