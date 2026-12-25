# Check that the DC and Stepper Motor HAT answers on I2C bus 1 at address 0x60, the default in the Adafruit library.
# Only the address is probed. No motor is driven.
from smbus2 import SMBus

with SMBus(1) as bus:
    try:
        bus.read_byte(0x60)
        print("0x60 answers: DC and Stepper Motor HAT")
    except OSError:
        print("0x60 silent: check I2C is enabled and the HAT is seated")
