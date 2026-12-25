# Check that the Serial Expansion HAT answers on I2C bus 1 at its default address, 0x48.
# The wiki says A0 and A1 are welded to 3.3 V by default, which gives 0x48. Only the address is probed; no register is written.
from smbus2 import SMBus

with SMBus(1) as bus:
    try:
        bus.read_byte(0x48)
        print("0x48 answers: SC16IS752 (Serial Expansion HAT)")
    except OSError:
        print("0x48 silent: check I2C is enabled and the A0/A1 resistors")
