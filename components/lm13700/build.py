"""LM13700 dual operational transconductance amplifier, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['AMP_BIAS1', 'DIODE_BIAS1', 'INP1', 'INN1', 'OUT1', 'VM', 'BUF_IN1', 'BUF_OUT1', 'BUF_OUT2', 'BUF_IN2', 'VP', 'OUT2', 'INN2', 'INP2', 'DIODE_BIAS2', 'AMP_BIAS2'], 'LM13700', 'Dual OTA', wide=False)
kit.export()
