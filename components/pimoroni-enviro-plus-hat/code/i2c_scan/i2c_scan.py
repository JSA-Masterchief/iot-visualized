# Scan I2C bus 1 on the Enviro + Air Quality board and report the two addresses the schematic names:
# 0x76 for the BME280 and 0x49 for the ADS1015. The LTR-559 address is not given in the schematic, so it is not checked.
# Only addresses are read. No sensor register is changed.
from smbus2 import SMBus

EXPECTED = {0x76: "BME280 temperature, humidity and pressure", 0x49: "ADS1015 ADC (gas sensor channels)"}

with SMBus(1) as bus:
    for addr, name in EXPECTED.items():
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent:  {name}")
