# Scan I2C bus 1 (GPIO2 SDA, GPIO3 SCL) for the Motor Driver HAT's PCA9685. Needs smbus2: pip install smbus2.
from smbus2 import SMBus

found = []
with SMBus(1) as bus:
    for addr in range(0x03, 0x78):
        try:
            bus.read_byte(addr)
            found.append(addr)
        except OSError:
            pass
print('Devices:', [hex(a) for a in found])
