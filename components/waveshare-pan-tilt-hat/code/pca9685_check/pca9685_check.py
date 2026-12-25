# Check that the PCA9685 on the Pan-Tilt HAT answers at its default address, 0x40 (the wiki's default address).
# Only the address is probed. No PWM register is written, so no servo moves.
from smbus2 import SMBus

with SMBus(1) as bus:
    try:
        bus.read_byte(0x40)
        print("0x40 answers: PCA9685 (pan servo on S1, tilt servo on S0)")
    except OSError:
        print("0x40 silent: check I2C is enabled and the HAT is seated")
