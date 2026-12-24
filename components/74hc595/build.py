"""74HC595 shift register, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['QB', 'QC', 'QD', 'QE', 'QF', 'QG', 'QH', 'GND', 'QH_', 'SRCLR', 'SRCLK', 'RCLK', 'OE', 'SER', 'QA', 'VCC'], '74HC595', 'TI', wide=False)
kit.export()
