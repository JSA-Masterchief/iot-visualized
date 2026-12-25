# Check that the 2-CH RS485 HAT's SC16IS752 overlay is in config.txt, then read the IRQ line on GPIO24.
# The wiki's overlay line is: dtoverlay=sc16is752-spi1,int_pin=24. The file is /boot/firmware/config.txt on newer
# Raspberry Pi OS and /boot/config.txt on older images, so both are checked.
from pathlib import Path
from gpiozero import DigitalInputDevice

found = False
for config in (Path("/boot/firmware/config.txt"), Path("/boot/config.txt")):
    if config.exists() and "sc16is752-spi1" in config.read_text():
        found = True
        break
print("sc16is752-spi1 overlay:", "found" if found else "not found (add it as the wiki says, then reboot)")

irq = DigitalInputDevice(24)
print("IRQ (GPIO24) level:", int(irq.value))
