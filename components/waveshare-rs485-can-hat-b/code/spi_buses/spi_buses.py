# Check the two SPI buses that the RS485/CAN HAT (B) uses: SPI0 for the CAN controller and SPI1 for the
# RS485 bridge. The wiki says SPI0 CE0 is the CAN chip select and SPI1 carries the SC16IS752 bridge.
# Only the device nodes are checked. Nothing is written to the HAT.
from pathlib import Path

for node in ("/dev/spidev0.0", "/dev/spidev1.0"):
    print(node, "present" if Path(node).exists() else "missing (enable SPI and the SPI1 overlay the wiki describes)")
