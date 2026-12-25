# Read the BUSY line of the Inky pHAT. The library's comment gives BUSY as GPIO17 (PIN11).
# This sketch only reads the line. It sends no panel commands, so the display is not updated.
from pathlib import Path
from gpiozero import DigitalInputDevice

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
busy = DigitalInputDevice(17)
print("BUSY (GPIO17) level:", int(busy.value))
