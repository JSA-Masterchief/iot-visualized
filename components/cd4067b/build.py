"""CD4067B 16-channel analog multiplexer, DIP-24. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['COM', 'CH7', 'CH6', 'CH5', 'CH4', 'CH3', 'CH2', 'CH1', 'CH0', 'A', 'B', 'VSS', 'D', 'C', 'INH', 'CH15', 'CH14', 'CH13', 'CH12', 'CH11', 'CH10', 'CH9', 'CH8', 'VDD'], 'CD4067B', 'TI CD4067B and CD4097B', wide=False)
kit.export()
