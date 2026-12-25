"""LM359 dual Norton amplifier, DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['ISETOUT', 'VOUTA', 'COMPA', 'GNDA', 'NC', 'IINMA', 'IINPA', 'ISETIN', 'IINPB', 'IINMB', 'GNDB', 'VP', 'COMPB', 'VOUTB'], 'LM359', 'TI', wide=False)
kit.export()
