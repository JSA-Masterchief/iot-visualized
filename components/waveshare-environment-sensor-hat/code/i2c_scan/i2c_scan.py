# Scan I2C bus 1 and report which of the Environment Sensor HAT's sensors answer.
# Addresses: 0x29 TSL25911FN, 0x53 LTR-390UV-1, 0x59 SGP40 (the wiki's size drawing and demo; the wiki's spec list says 0x60),
# 0x68 ICM-20948, 0x76 BME280. Only address probes are sent; no sensor register is changed.
from smbus2 import SMBus

EXPECTED = {
    0x29: "TSL25911FN light sensor",
    0x53: "LTR-390UV-1 UV sensor",
    0x59: "SGP40 VOC sensor",
    0x68: "ICM-20948 9-axis sensor",
    0x76: "BME280 temperature, humidity and pressure",
}

with SMBus(1) as bus:
    for addr, name in EXPECTED.items():
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent:  {name}")
