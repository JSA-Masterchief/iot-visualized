"""CD4051B analog multiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CH4', 'CH6', 'COM', 'CH7', 'CH5', 'INH', 'VEE', 'VSS', 'C', 'B', 'A', 'CH3', 'CH0', 'CH1', 'CH2', 'VDD'], 'CD4051BE', 'TI', wide=False)
kit.export()
