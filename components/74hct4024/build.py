"""74HCT4024 7-stage binary ripple counter (DIP-14), DIP-14. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CP', 'MR', 'Q7', 'Q6', 'Q5', 'Q4', 'GND', 'NC8', 'Q3', 'NC10', 'Q2', 'Q1', 'NC13', 'VCC'], '74HCT4024', 'TI CD74HCT4024', wide=False)
kit.export()
