# Scan the I2C bus that the Sense HAT uses (bus 1: GPIO2 SDA, GPIO3 SCL) and report which of its devices answer.
# The addresses come from the kernel overlay rpi-sense-overlay.dts. The Sense HAT docs use `i2cset -y -f 1 0x46`,
# so bus 1 is the right bus. No sensor registers are read: this only checks that each device answers.
from smbus2 import SMBus

EXPECTED = {
    0x46: "Sense HAT controller (LED matrix and joystick)",
    0x1C: "LSM9DS1 magnetometer",
    0x6A: "LSM9DS1 accelerometer and gyroscope",
    0x5C: "LPS25H pressure sensor",
}

with SMBus(1) as bus:
    for addr, name in EXPECTED.items():
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent:  {name}")
