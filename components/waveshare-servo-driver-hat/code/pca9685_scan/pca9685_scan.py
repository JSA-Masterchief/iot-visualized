# Scan I2C bus 1 for the PCA9685 on the Servo Driver HAT. The wiki says the default address is 0x40 and that
# the chip also answers as 0x70 (its ALLCALL address). Only addresses are checked; no PWM register is written.
from smbus2 import SMBus

with SMBus(1) as bus:
    for addr, name in ((0x40, "PCA9685 default address"), (0x70, "PCA9685 ALLCALL address")):
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent: {name}")
