# Check the SPI device and read the BUSY line of the 2.13 inch e-Paper HAT.
# Wiki table: DIN = MOSI (GPIO10), CLK = SCLK (GPIO11), CS = CE0 (GPIO8), DC = GPIO25, RST = GPIO17, BUSY = GPIO24.
# This sketch only reads the lines. It sends no panel commands, so the panel is not refreshed.
from pathlib import Path
from gpiozero import DigitalInputDevice

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
busy = DigitalInputDevice(24)
print("BUSY (GPIO24) level:", int(busy.value))
