"""SN74ACT153 dual 4-to-1 data selector/multiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['G1', 'B', 'C13', 'C12', 'C11', 'C10', 'Y1', 'GND', 'Y2', 'C20', 'C21', 'C22', 'C23', 'A', 'G2', 'VCC'], 'SN74ACT153', 'TI SN74ACT153', wide=False)
kit.export()
