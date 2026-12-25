# Scan I2C bus 1 and list the addresses that answer. The wiki names the INA219 monitor, but its address is not
# given on the page, so every address is probed. Only read probes are sent; no register is changed.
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
