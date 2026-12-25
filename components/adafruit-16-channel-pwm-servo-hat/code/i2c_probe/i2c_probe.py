# Scan I2C bus 1 and list the addresses that answer. The guide says the HAT uses two pins (I2C) and does not
# give the chip's address on the page, so every address is probed. Only read probes are sent; no servo moves.
from smbus2 import SMBus

found = []
with SMBus(1) as bus:
    for addr in range(0x03, 0x78):
        try:
            bus.read_byte(addr)
            found.append(addr)
        except OSError:
            pass
print("answering addresses:", ", ".join(f"0x{a:02X}" for a in found) or "none")
