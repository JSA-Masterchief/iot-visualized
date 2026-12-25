# Check the SPI bus and the interrupt line that the CAN part of the RS485/CAN HAT uses.
# Wiki pin table: MISO GPIO9, MOSI GPIO10, SCK GPIO11, CS on CE0 (GPIO8), INT on GPIO25.
# The MCP2515 is on SPI0, so /dev/spidev0.0 should exist once SPI is enabled. This reads the lines only.
from pathlib import Path
from gpiozero import DigitalInputDevice

spi = Path("/dev/spidev0.0")
print("SPI0 CE0 device:", "present" if spi.exists() else "missing (enable SPI in raspi-config)")
interrupt = DigitalInputDevice(25)
print("CAN interrupt line (GPIO25) level:", int(interrupt.value))
