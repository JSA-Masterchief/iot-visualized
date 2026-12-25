"""74HCT4051 8-channel analog multiplexer, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['CH4', 'CH6', 'COM', 'CH7', 'CH5', 'E', 'VEE', 'GND', 'S2', 'S1', 'S0', 'CH3', 'CH0', 'CH1', 'CH2', 'VCC'], 'CD74HCT4051', 'TI', wide=False)
kit.export()
