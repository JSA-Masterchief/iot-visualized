"""CD40161B 4-bit synchronous binary counter (asynchronous clear), DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLR', 'CLK', 'P1', 'P2', 'P3', 'P4', 'PE', 'VSS', 'LOAD', 'TE', 'Q4', 'Q3', 'Q2', 'Q1', 'CO', 'VDD'], 'CD40161B', 'TI CD40160B / CD40161B / CD40162B / CD40163B', wide=False)
kit.export()
