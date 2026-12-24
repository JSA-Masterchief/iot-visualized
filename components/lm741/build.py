"""LM741 operational amplifier, DIP-8. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['NULL1', 'IN_N', 'IN_P', 'VNEG', 'NULL2', 'OUT', 'VPOS', 'NC'], 'LM741', 'TI', wide=False)
kit.export()
