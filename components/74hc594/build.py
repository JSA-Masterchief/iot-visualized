"""74HC594 8-bit shift register with output latch, DIP-16. Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows 7.62 mm apart)."""
import kit, fam
kit.start()
fam.dip(['QB', 'QC', 'QD', 'QE', 'QF', 'QG', 'QH', 'GND', 'QHP', 'SRCLR', 'SRCLK', 'RCLK', 'RCLR', 'SER', 'QA', 'VCC'], 'SN74HC594', 'TI', wide=False)
kit.export()
