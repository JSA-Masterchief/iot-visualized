"""CD40193B presettable binary up/down counter, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['J2', 'Q2', 'Q1', 'CDN', 'CUP', 'Q3', 'Q4', 'VSS', 'J4', 'J3', 'PEN', 'CARRY', 'BORROW', 'RST', 'J1', 'VDD'], 'CD40193B', 'TI CD40192B / CD40193B', wide=False)
kit.export()
