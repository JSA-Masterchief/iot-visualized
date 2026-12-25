"""CD40175B quad D-type flip-flop, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CLEAR', 'Q1', 'Q1N', 'D1', 'D2', 'Q2N', 'Q2', 'VSS', 'CLK', 'Q3', 'Q3N', 'D3', 'D4', 'Q4N', 'Q4', 'VDD'], 'CD40175B', 'TI CD40175B', wide=False)
kit.export()
