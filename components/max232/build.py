"""MAX232 RS-232 transceiver, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['C1P', 'VSP', 'C1M', 'C2P', 'C2M', 'VSM', 'T2OUT', 'R2IN', 'R2OUT', 'T2IN', 'T1IN', 'R1OUT', 'R1IN', 'T1OUT', 'GND', 'VCC'], 'MAX232', 'TI', wide=False)
kit.export()
